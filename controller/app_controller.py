"""
Controller principal da aplicação YoutCatcher.
"""
import json
import os
from pathlib import Path
from typing import Optional, Callable, Dict, Any
from datetime import datetime

from model.video_model import VideoModel, VideoInfo, DownloadRequest, DownloadResult, QualityOption
from model.history_model import HistoryEntry
from service.download_service import DownloadService
from service.history_service import HistoryService
from utils.logger import get_logger, setup_logger
from utils.validators import get_validator


class ConfigManager:
    """Gerenciador de configurações da aplicação."""
    
    def __init__(self, config_path: str = "config/config.json"):
        """
        Inicializa o gerenciador de configurações.
        
        Args:
            config_path: Caminho para o arquivo de configuração
        """
        self.config_path = Path(config_path)
        self.config = self._load_default_config()
        self.logger = get_logger()
        self._load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Carrega a configuração padrão."""
        return {
            "app": {
                "name": "YoutCatcher",
                "version": "1.0.0",
                "author": "Augusto Almeida"
            },
            "download": {
                "default_quality": "high_quality",
                "default_output_path": "Vídeos",
                "max_concurrent_downloads": 1,
                "retry_attempts": 3,
                "retry_delay": 5
            },
            "ui": {
                "theme": "system",
                "window_size": {"width": 800, "height": 800},
                "window_position": {"x": 100, "y": 100},
                "remember_window_position": True,
                "show_notifications": True
            },
            "history": {
                "max_entries": 100,
                "auto_cleanup_days": 30,
                "save_download_history": True
            },
            "logging": {
                "level": "INFO",
                "max_file_size_mb": 10,
                "backup_count": 5,
                "log_to_console": True
            },
            "advanced": {
                "enable_debug_mode": False,
                "custom_ytdl_opts": {},
                "proxy": None,
                "cookies_file": None
            }
        }
    
    def _load_config(self):
        """Carrega a configuração do arquivo."""
        if not self.config_path.exists():
            self.logger.warning(f"Arquivo de configuração não encontrado: {self.config_path}")
            self._save_config()
            return
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                loaded_config = json.load(f)
                self._merge_config(loaded_config)
            self.logger.info(f"Configuração carregada: {self.config_path}")
        except Exception as e:
            self.logger.error(f"Erro ao carregar configuração: {str(e)}")
    
    def _merge_config(self, loaded_config: Dict[str, Any]):
        """Mescla a configuração carregada com a padrão."""
        def merge_dict(default: dict, loaded: dict):
            for key, value in loaded.items():
                if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                    merge_dict(default[key], value)
                else:
                    default[key] = value
        
        merge_dict(self.config, loaded_config)
    
    def _save_config(self):
        """Salva a configuração no arquivo."""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Configuração salva: {self.config_path}")
        except Exception as e:
            self.logger.error(f"Erro ao salvar configuração: {str(e)}")
    
    def get(self, key_path: str, default=None):
        """
        Obtém um valor da configuração usando notação de ponto.
        
        Args:
            key_path: Caminho da chave (ex: 'ui.theme')
            default: Valor padrão se a chave não existir
            
        Returns:
            Valor da configuração
        """
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any):
        """
        Define um valor na configuração usando notação de ponto.
        
        Args:
            key_path: Caminho da chave (ex: 'ui.theme')
            value: Valor a ser definido
        """
        keys = key_path.split('.')
        config = self.config
        
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        config[keys[-1]] = value
        self._save_config()
    
    def save(self):
        """Salva a configuração atual."""
        self._save_config()


class AppController:
    """Controller principal da aplicação."""
    
    def __init__(self):
        """Inicializa o controller."""
        # Obtém o logger (não configura novamente para evitar duplicação)
        self.logger = get_logger()
        
        # Inicializa componentes
        self.config_manager = ConfigManager()
        self.validator = get_validator()
        self.video_model = VideoModel()
        self.download_service = DownloadService()
        self.history_service = HistoryService()
        
        # Callbacks para a view
        self._progress_callback: Optional[Callable[[float], None]] = None
        self._status_callback: Optional[Callable[[str], None]] = None
        self._download_complete_callback: Optional[Callable[[DownloadResult], None]] = None
        
        # Estado da aplicação
        self._is_downloading = False
        self._current_download_request: Optional[DownloadRequest] = None
        
        self.logger.info("Controller inicializado")
    
    def set_progress_callback(self, callback: Callable[[float], None]):
        """Define o callback de progresso."""
        self._progress_callback = callback
        self.download_service.set_progress_callback(callback)
    
    def set_status_callback(self, callback: Callable[[str], None]):
        """Define o callback de status."""
        self._status_callback = callback
    
    def set_download_complete_callback(self, callback: Callable[[DownloadResult], None]):
        """Define o callback de download completo."""
        self._download_complete_callback = callback
    
    def _update_status(self, status: str):
        """Atualiza o status da aplicação."""
        if self._status_callback:
            self._status_callback(status)
        self.logger.info(f"Status: {status}")
    
    def validate_url(self, url: str) -> tuple[bool, Optional[str]]:
        """
        Valida uma URL do YouTube.
        
        Args:
            url: URL a ser validada
            
        Returns:
            Tupla (é_válida, mensagem_erro)
        """
        return self.validator.url_validator.validate_url(url)
    
    def get_video_info(self, url: str) -> tuple[bool, Optional[VideoInfo], Optional[str]]:
        """
        Obtém informações de um vídeo.
        
        Args:
            url: URL do vídeo
            
        Returns:
            Tupla (sucesso, video_info, mensagem_erro)
        """
        try:
            self._update_status("Obtendo informações do vídeo...")
            
            # Valida a URL primeiro
            is_valid, error = self.validate_url(url)
            if not is_valid:
                return False, None, error
            
            # Obtém as informações
            video_info = self.download_service.get_video_info(url)
            self.video_model.video_info = video_info
            
            self._update_status("Informações obtidas com sucesso")
            return True, video_info, None
            
        except Exception as e:
            error_msg = f"Erro ao obter informações: {str(e)}"
            self.logger.error(error_msg)
            return False, None, error_msg
    
    def start_download(
        self, 
        url: str, 
        quality: str, 
        output_path: str
    ) -> tuple[bool, Optional[str]]:
        """
        Inicia um download.
        
        Args:
            url: URL do vídeo
            quality: Qualidade do download
            output_path: Caminho de saída
            
        Returns:
            Tupla (sucesso, mensagem_erro)
        """
        if self._is_downloading:
            return False, "Já há um download em andamento"
        
        try:
            self._update_status("Preparando download...")
            
            # Valida a requisição
            is_valid, error = self.validator.validate_download_request(url, output_path, quality)
            if not is_valid:
                return False, error
            
            # Obtém informações quando ainda não há dados ou a URL mudou.
            if (
                not self.video_model.has_video_info()
                or self.video_model.video_info.url != url
            ):
                success, video_info, error = self.get_video_info(url)
                if not success:
                    return False, error
            
            # Cria a requisição de download
            quality_enum = QualityOption(quality)
            request = DownloadRequest(
                video_info=self.video_model.video_info,
                quality=quality_enum,
                output_path=output_path
            )
            
            self._current_download_request = request
            self._is_downloading = True
            
            # Inicia o download em uma thread separada
            import threading
            download_thread = threading.Thread(
                target=self._download_worker,
                args=(request,),
                daemon=True
            )
            download_thread.start()
            
            return True, None
            
        except Exception as e:
            error_msg = f"Erro ao iniciar download: {str(e)}"
            self.logger.error(error_msg)
            self._is_downloading = False
            return False, error_msg
    
    def _download_worker(self, request: DownloadRequest):
        """Worker thread para download."""
        try:
            self._update_status("Baixando...")
            self.logger.info(f"Iniciando worker de download para: {request.video_info.url}")
            
            # Faz o download
            result = self.download_service.download_video(request)
            self.logger.info(f"Resultado do download: {result.success}")
            
            # Adiciona ao histórico
            if self.config_manager.get('history.save_download_history', True):
                try:
                    self.history_service.add_download(
                        request.video_info,
                        request.quality,
                        result,
                        result.file_path or request.output_path
                    )
                    self.logger.info("Download adicionado ao histórico")
                except Exception as history_error:
                    self.logger.error(f"Erro ao adicionar ao histórico: {str(history_error)}")
            
            # Atualiza o modelo
            self.video_model.download_result = result
            
            # Chama o callback de conclusão
            if self._download_complete_callback:
                try:
                    self._download_complete_callback(result)
                except Exception as callback_error:
                    self.logger.error(f"Erro no callback: {str(callback_error)}")
            
            if result.success:
                self._update_status("Download concluído!")
                self.logger.info("Download concluído com sucesso")
            elif result.error_message and "cancelado" in result.error_message.lower():
                self._update_status("Download cancelado")
                self.logger.info("Download cancelado pelo usuário")
            else:
                self._update_status(f"Erro: {result.error_message}")
                self.logger.error(f"Download falhou: {result.error_message}")
            
        except Exception as e:
            error_msg = f"Erro no download: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            self._update_status(f"Erro: {error_msg}")
            
            # Cria um resultado de erro
            error_result = DownloadResult(
                success=False,
                error_message=error_msg
            )
            
            if self._download_complete_callback:
                try:
                    self._download_complete_callback(error_result)
                except Exception as callback_error:
                    self.logger.error(f"Erro no callback de erro: {str(callback_error)}")
        
        finally:
            self._is_downloading = False
            self._current_download_request = None
            self.logger.info("Worker de download finalizado")
    
    def cancel_download(self) -> bool:
        """
        Cancela o download atual.
        
        Returns:
            True se o download foi cancelado
        """
        if not self._is_downloading:
            return False
        
        self.download_service.cancel_download()
        self._update_status("Cancelando download...")
        
        return True
    
    def get_recent_downloads(self, limit: int = 10) -> list[HistoryEntry]:
        """
        Obtém os downloads recentes.
        
        Args:
            limit: Número máximo de downloads
            
        Returns:
            Lista dos downloads recentes
        """
        return self.history_service.get_recent_downloads(limit)
    
    def get_download_statistics(self) -> Dict[str, Any]:
        """
        Obtém estatísticas dos downloads.
        
        Returns:
            Dicionário com estatísticas
        """
        return self.history_service.get_statistics()
    
    def clear_history(self):
        """Limpa o histórico de downloads."""
        self.history_service.clear_history()
        self.logger.info("Histórico limpo")
    
    def remove_download_from_history(self, entry_id: str) -> bool:
        """
        Remove um download do histórico.
        
        Args:
            entry_id: ID da entrada
            
        Returns:
            True se foi removido com sucesso
        """
        return self.history_service.remove_download(entry_id)
    
    def get_config(self, key_path: str, default=None):
        """
        Obtém um valor da configuração.
        
        Args:
            key_path: Caminho da chave
            default: Valor padrão
            
        Returns:
            Valor da configuração
        """
        return self.config_manager.get(key_path, default)
    
    def set_config(self, key_path: str, value: Any):
        """
        Define um valor na configuração.
        
        Args:
            key_path: Caminho da chave
            value: Valor a ser definido
        """
        self.config_manager.set(key_path, value)
    
    def save_config(self):
        """Salva a configuração atual."""
        self.config_manager.save()
    
    def get_default_output_path(self) -> str:
        """Get the default output path for downloads."""
        try:
            # Get from VideoModel
            return str(VideoModel.get_videos_dir())
        except Exception as e:
            self.logger.error(f"Error getting default output path: {str(e)}")
            # Fallback to user's home directory
            return str(Path.home() / 'YoutCatcher')
    
    def get_available_qualities(self) -> list[tuple[str, str]]:
        """
        Obtém as qualidades disponíveis.
        
        Returns:
            Lista de tuplas (valor, descrição)
        """
        return [
            (QualityOption.HIGH_QUALITY.value, "Alta qualidade (1080p)"),
            (QualityOption.MEDIUM_QUALITY.value, "Qualidade média (720p)"),
            (QualityOption.AUDIO_ONLY.value, "Apenas áudio (MP3)")
        ]
    
    def is_downloading(self) -> bool:
        """
        Verifica se há um download em andamento.
        
        Returns:
            True se estiver baixando
        """
        return self._is_downloading
    
    def get_current_download_info(self) -> Optional[Dict[str, Any]]:
        """
        Obtém informações do download atual.
        
        Returns:
            Dicionário com informações ou None
        """
        if not self._current_download_request:
            return None
        
        return {
            "url": self._current_download_request.video_info.url,
            "title": self._current_download_request.video_info.title,
            "quality": self._current_download_request.quality.value,
            "output_path": self._current_download_request.output_path,
            "requested_at": self._current_download_request.requested_at.isoformat()
        }
    
    def test_connection(self) -> bool:
        """
        Testa a conexão com o YouTube.
        
        Returns:
            True se a conexão estiver funcionando
        """
        return self.download_service.test_connection()
    
    def cleanup_old_history(self) -> int:
        """
        Limpa entradas antigas do histórico.
        
        Returns:
            Número de entradas removidas
        """
        days = self.get_config('history.auto_cleanup_days', 30)
        return self.history_service.cleanup_old_entries(days)
    
    def shutdown(self):
        """Encerra a aplicação."""
        self.logger.info("Encerrando aplicação...")
        
        # Cancela download se estiver em andamento
        if self._is_downloading:
            self.cancel_download()
        
        # Salva configurações
        self.save_config()
        
        # Limpa histórico antigo se configurado
        if self.get_config('history.auto_cleanup_days', 0) > 0:
            self.cleanup_old_history()
        
        self.logger.info("Aplicação encerrada")
