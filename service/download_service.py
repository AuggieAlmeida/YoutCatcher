"""
Serviço de download de vídeos do YouTube.
"""
import os
import time
from pathlib import Path
from typing import Optional, Callable, Dict, Any
from datetime import datetime

import yt_dlp
from yt_dlp.utils import DownloadError

from model.video_model import (
    VideoInfo, 
    DownloadRequest, 
    DownloadResult, 
    QualityOption
)
from utils.logger import get_logger
from utils.validators import get_validator


class DownloadCancelled(Exception):
    """Sinaliza que o usuário pediu cancelamento do download."""


class DownloadProgressCallback:
    """Callback para progresso de download."""
    
    def __init__(
        self,
        progress_callback: Optional[Callable[[float], None]] = None,
        cancel_requested: Optional[Callable[[], bool]] = None,
    ):
        """
        Inicializa o callback.
        
        Args:
            progress_callback: Função para receber atualizações de progresso
        """
        self.progress_callback = progress_callback
        self.cancel_requested = cancel_requested
        self.logger = get_logger()
    
    def __call__(self, d: Dict[str, Any]):
        """
        Callback chamado pelo yt-dlp durante o download.
        
        Args:
            d: Dicionário com informações do progresso
        """
        try:
            if self.cancel_requested and self.cancel_requested():
                raise DownloadCancelled("Download cancelado pelo usuário")

            if d['status'] == 'downloading':
                if 'total_bytes' in d and d['total_bytes'] and d['total_bytes'] > 0:
                    percent = (d['downloaded_bytes'] / d['total_bytes']) * 100
                    if self.progress_callback:
                        self.progress_callback(percent)
                    
                    # Log apenas a cada 10% para não poluir
                    if int(percent) % 10 == 0 and percent > 0:
                        self.logger.info(f"Progresso: {percent:.1f}%")
            
            elif d['status'] == 'finished':
                self.logger.info("Download concluído")
                
        except DownloadCancelled:
            raise
        except Exception as e:
            self.logger.error(f"Erro no callback de progresso: {str(e)}")


class DownloadService:
    """Serviço para download de vídeos do YouTube."""
    
    def __init__(self):
        # Obtém o logger (não configura novamente)
        self.logger = get_logger()
        self.validator = get_validator()
        self._progress_callback: Optional[Callable[[float], None]] = None
        self._cancel_requested = False
    
    def set_progress_callback(self, callback: Callable[[float], None]):
        """
        Define o callback de progresso.
        
        Args:
            callback: Função para receber atualizações de progresso
        """
        self._progress_callback = callback

    def cancel_download(self) -> None:
        """Solicita o cancelamento do download em andamento."""
        self._cancel_requested = True

    def _is_cancel_requested(self) -> bool:
        return self._cancel_requested
    
    def get_video_info(self, url: str) -> VideoInfo:
        """
        Obtém informações de um vídeo do YouTube.
        
        Args:
            url: URL do vídeo
            
        Returns:
            Informações do vídeo
            
        Raises:
            ValueError: Se a URL for inválida
            DownloadError: Se houver erro ao obter informações
        """
        # Valida a URL
        is_valid, error = self.validator.url_validator.validate_url(url)
        if not is_valid:
            raise ValueError(f"URL inválida: {error}")
        
        self.logger.info(f"Obtendo informações do vídeo: {url}")
        
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                video_info = VideoInfo(
                    url=url,
                    title=info.get('title', 'Título não disponível'),
                    duration=info.get('duration'),
                    thumbnail_url=info.get('thumbnail'),
                    uploader=info.get('uploader'),
                    upload_date=info.get('upload_date'),
                    view_count=info.get('view_count'),
                    description=info.get('description')
                )
                
                self.logger.info(f"Informações obtidas: {video_info.title}")
                return video_info
                
        except Exception as e:
            self.logger.error(f"Erro ao obter informações do vídeo: {str(e)}")
            raise DownloadError(f"Erro ao obter informações do vídeo: {str(e)}")
    
    def _get_ydl_opts(self, request: DownloadRequest) -> Dict[str, Any]:
        """
        Gera as opções do yt-dlp baseadas na requisição.
        
        Args:
            request: Requisição de download
            
        Returns:
            Opções do yt-dlp
        """
        output_path = Path(request.output_path)
        output_dir = output_path.parent
        filename = output_path.stem
        extension = output_path.suffix or '.%(ext)s'
        
        # Configurações base
        opts = {
            'outtmpl': str(output_dir / f"{filename}{extension}"),
            'progress_hooks': [
                DownloadProgressCallback(
                    self._progress_callback,
                    self._is_cancel_requested,
                )
            ],
            'quiet': False,
            'no_warnings': False,
        }
        
        # Configurações por qualidade
        if request.quality == QualityOption.HIGH_QUALITY:
            opts.update({
                'format': 'best[height<=1080]/best',
                'merge_output_format': 'mp4',
            })
        elif request.quality == QualityOption.MEDIUM_QUALITY:
            opts.update({
                'format': 'best[height<=720]/best',
                'merge_output_format': 'mp4',
            })
        elif request.quality == QualityOption.AUDIO_ONLY:
            opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': str(output_dir / f"{filename}.%(ext)s"),
            })
        
        return opts
    
    def download_video(self, request: DownloadRequest) -> DownloadResult:
        """
        Faz o download de um vídeo.
        
        Args:
            request: Requisição de download
            
        Returns:
            Resultado do download
        """
        start_time = time.time()
        self._cancel_requested = False
        
        self.logger.info(
            f"Iniciando download - "
            f"URL: {request.video_info.url}, "
            f"Qualidade: {request.quality.value}"
        )
        
        try:
            # Valida a requisição
            is_valid, error = self.validator.validate_download_request(
                request.video_info.url,
                request.output_path,
                request.quality.value
            )
            if not is_valid:
                return DownloadResult(
                    success=False,
                    error_message=f"Requisição inválida: {error}"
                )
            
            # Gera as opções do yt-dlp
            ydl_opts = self._get_ydl_opts(request)
            
            # Adiciona opções de segurança
            ydl_opts.update({
                'no_check_certificate': False,
                'ignoreerrors': False,
                'extract_flat': False,
                'writethumbnail': False,
                'writeinfojson': False,
                'writesubtitles': False,
                'writeautomaticsub': False,
            })
            
            self.logger.info(f"Opções do yt-dlp: {ydl_opts}")
            
            # Faz o download
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                try:
                    ydl.download([request.video_info.url])
                except Exception as download_error:
                    if self._cancel_requested:
                        raise DownloadCancelled("Download cancelado pelo usuário")
                    self.logger.error(f"Erro durante download: {str(download_error)}")
                    raise download_error
            
            # Verifica se o arquivo foi criado
            output_path = Path(request.output_path)
            if not output_path.exists():
                # Tenta encontrar o arquivo com extensão correta
                output_dir = output_path.parent
                filename = output_path.stem
                
                self.logger.info(f"Procurando arquivo em: {output_dir}")
                
                # Procura por arquivos com o nome base
                found_files = list(output_dir.glob(f"{filename}.*"))
                self.logger.info(f"Arquivos encontrados: {found_files}")
                
                for file in found_files:
                    if file.is_file() and file.stat().st_size > 0:
                        output_path = file
                        self.logger.info(f"Arquivo encontrado: {output_path}")
                        break
                else:
                    return DownloadResult(
                        success=False,
                        error_message="Arquivo não foi criado após o download"
                    )
            
            # Verifica se o arquivo tem tamanho válido
            if output_path.stat().st_size == 0:
                return DownloadResult(
                    success=False,
                    error_message="Arquivo foi criado mas está vazio"
                )
            
            # Calcula o tamanho do arquivo
            file_size = output_path.stat().st_size
            download_duration = time.time() - start_time
            
            self.logger.info(
                f"Download concluído - "
                f"Arquivo: {output_path}, "
                f"Tamanho: {file_size} bytes, "
                f"Duração: {download_duration:.2f}s"
            )
            
            return DownloadResult(
                success=True,
                file_path=str(output_path),
                file_size=file_size,
                download_duration=download_duration
            )
            
        except DownloadCancelled as e:
            self.logger.info(str(e))
            return DownloadResult(
                success=False,
                error_message=str(e)
            )
        except DownloadError as e:
            if self._cancel_requested:
                return DownloadResult(
                    success=False,
                    error_message="Download cancelado pelo usuário"
                )
            error_msg = f"Erro do yt-dlp: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            return DownloadResult(
                success=False,
                error_message=error_msg
            )
        except Exception as e:
            error_msg = f"Erro inesperado: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            return DownloadResult(
                success=False,
                error_message=error_msg
            )
    
    def get_available_formats(self, url: str) -> list:
        """
        Obtém os formatos disponíveis para um vídeo.
        
        Args:
            url: URL do vídeo
            
        Returns:
            Lista de formatos disponíveis
        """
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info.get('formats', [])
                
        except Exception as e:
            self.logger.error(f"Erro ao obter formatos: {str(e)}")
            return []
    
    def test_connection(self) -> bool:
        """
        Testa a conexão com o YouTube.
        
        Returns:
            True se a conexão estiver funcionando
        """
        try:
            # URL de teste (vídeo público do YouTube)
            test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
            
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.extract_info(test_url, download=False)
            
            self.logger.info("Teste de conexão bem-sucedido")
            return True
            
        except Exception as e:
            self.logger.error(f"Teste de conexão falhou: {str(e)}")
            return False
