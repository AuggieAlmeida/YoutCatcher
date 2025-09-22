"""
Serviço para gerenciar histórico de downloads.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from model.history_model import HistoryModel, HistoryEntry
from model.video_model import VideoInfo, DownloadResult, QualityOption
from utils.logger import get_logger


class HistoryService:
    """Serviço para gerenciar histórico de downloads."""
    
    def __init__(self, history_file: str = "downloads_history.json"):
        """
        Inicializa o serviço de histórico.
        
        Args:
            history_file: Caminho para o arquivo de histórico
        """
        self.history_model = HistoryModel(history_file)
        # Obtém o logger (não configura novamente)
        self.logger = get_logger()
    
    def add_download(
        self, 
        video_info: VideoInfo, 
        quality: QualityOption, 
        result: DownloadResult,
        file_path: str
    ) -> HistoryEntry:
        """
        Adiciona um download ao histórico.
        
        Args:
            video_info: Informações do vídeo
            quality: Qualidade do download
            result: Resultado do download
            file_path: Caminho do arquivo baixado
            
        Returns:
            Entrada do histórico criada
        """
        entry = HistoryEntry.from_download_result(
            video_info, quality, result, file_path
        )
        
        self.history_model.add_entry(entry)
        
        if result.success:
            self.logger.info(f"Download adicionado ao histórico: {video_info.title}")
        else:
            self.logger.warning(f"Download falhado adicionado ao histórico: {video_info.title}")
        
        return entry
    
    def get_recent_downloads(self, limit: int = 10) -> List[HistoryEntry]:
        """
        Obtém os downloads mais recentes.
        
        Args:
            limit: Número máximo de downloads a retornar
            
        Returns:
            Lista dos downloads mais recentes
        """
        return self.history_model.get_recent_entries(limit)
    
    def get_all_downloads(self) -> List[HistoryEntry]:
        """
        Obtém todos os downloads do histórico.
        
        Returns:
            Lista de todos os downloads
        """
        return self.history_model.get_all_entries()
    
    def get_successful_downloads(self) -> List[HistoryEntry]:
        """
        Obtém apenas os downloads bem-sucedidos.
        
        Returns:
            Lista dos downloads bem-sucedidos
        """
        return self.history_model.get_successful_downloads()
    
    def get_failed_downloads(self) -> List[HistoryEntry]:
        """
        Obtém apenas os downloads que falharam.
        
        Returns:
            Lista dos downloads que falharam
        """
        return self.history_model.get_failed_downloads()
    
    def get_downloads_by_quality(self, quality: QualityOption) -> List[HistoryEntry]:
        """
        Obtém downloads filtrados por qualidade.
        
        Args:
            quality: Qualidade a filtrar
            
        Returns:
            Lista de downloads com a qualidade especificada
        """
        return self.history_model.get_entries_by_quality(quality)
    
    def get_downloads_by_date_range(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[HistoryEntry]:
        """
        Obtém downloads dentro de um intervalo de datas.
        
        Args:
            start_date: Data de início
            end_date: Data de fim
            
        Returns:
            Lista de downloads no intervalo especificado
        """
        return self.history_model.get_entries_by_date_range(start_date, end_date)
    
    def get_downloads_today(self) -> List[HistoryEntry]:
        """
        Obtém downloads de hoje.
        
        Returns:
            Lista de downloads de hoje
        """
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        tomorrow = today + timedelta(days=1)
        
        return self.get_downloads_by_date_range(today, tomorrow)
    
    def get_downloads_this_week(self) -> List[HistoryEntry]:
        """
        Obtém downloads desta semana.
        
        Returns:
            Lista de downloads desta semana
        """
        today = datetime.now()
        start_of_week = today - timedelta(days=today.weekday())
        start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
        
        return self.get_downloads_by_date_range(start_of_week, today)
    
    def get_downloads_this_month(self) -> List[HistoryEntry]:
        """
        Obtém downloads deste mês.
        
        Returns:
            Lista de downloads deste mês
        """
        today = datetime.now()
        start_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        return self.get_downloads_by_date_range(start_of_month, today)
    
    def search_downloads(self, query: str) -> List[HistoryEntry]:
        """
        Busca downloads por título do vídeo.
        
        Args:
            query: Termo de busca
            
        Returns:
            Lista de downloads que correspondem à busca
        """
        return self.history_model.search_entries(query)
    
    def remove_download(self, entry_id: str) -> bool:
        """
        Remove um download do histórico.
        
        Args:
            entry_id: ID da entrada a ser removida
            
        Returns:
            True se a entrada foi removida, False caso contrário
        """
        success = self.history_model.remove_entry(entry_id)
        
        if success:
            self.logger.info(f"Download removido do histórico: {entry_id}")
        else:
            self.logger.warning(f"Falha ao remover download do histórico: {entry_id}")
        
        return success
    
    def clear_history(self):
        """Limpa todo o histórico."""
        self.history_model.clear_history()
        self.logger.info("Histórico limpo")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Obtém estatísticas do histórico.
        
        Returns:
            Dicionário com estatísticas
        """
        stats = self.history_model.get_statistics()
        
        # Adiciona estatísticas calculadas
        all_downloads = self.get_all_downloads()
        if all_downloads:
            # Estatísticas por qualidade
            quality_stats = {}
            for quality in QualityOption:
                quality_downloads = self.get_downloads_by_quality(quality)
                quality_stats[quality.value] = len(quality_downloads)
            
            stats['quality_distribution'] = quality_stats
            
            # Downloads por período
            stats['downloads_today'] = len(self.get_downloads_today())
            stats['downloads_this_week'] = len(self.get_downloads_this_week())
            stats['downloads_this_month'] = len(self.get_downloads_this_month())
            
            # Tamanho total dos arquivos
            total_size = sum(
                entry.file_size for entry in all_downloads 
                if entry.file_size is not None
            )
            stats['total_size_mb'] = total_size / (1024 * 1024)  # Converte para MB
            
            # Duração média de download
            durations = [
                entry.download_duration for entry in all_downloads 
                if entry.download_duration is not None
            ]
            if durations:
                stats['average_download_duration'] = sum(durations) / len(durations)
            else:
                stats['average_download_duration'] = 0.0
        
        return stats
    
    def export_history(self, file_path: str) -> bool:
        """
        Exporta o histórico para um arquivo.
        
        Args:
            file_path: Caminho do arquivo de exportação
            
        Returns:
            True se a exportação foi bem-sucedida
        """
        try:
            import json
            
            all_downloads = self.get_all_downloads()
            data = [entry.to_dict() for entry in all_downloads]
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Histórico exportado para: {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao exportar histórico: {str(e)}")
            return False
    
    def import_history(self, file_path: str) -> bool:
        """
        Importa histórico de um arquivo.
        
        Args:
            file_path: Caminho do arquivo de importação
            
        Returns:
            True se a importação foi bem-sucedida
        """
        try:
            import json
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Limpa o histórico atual
            self.clear_history()
            
            # Adiciona as entradas importadas
            for entry_data in data:
                entry = HistoryEntry.from_dict(entry_data)
                self.history_model.add_entry(entry)
            
            self.logger.info(f"Histórico importado de: {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao importar histórico: {str(e)}")
            return False
    
    def cleanup_old_entries(self, days: int = 30) -> int:
        """
        Remove entradas antigas do histórico.
        
        Args:
            days: Número de dias para manter no histórico
            
        Returns:
            Número de entradas removidas
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        all_entries = self.get_all_downloads()
        
        removed_count = 0
        for entry in all_entries:
            if entry.downloaded_at < cutoff_date:
                if self.remove_download(entry.id):
                    removed_count += 1
        
        if removed_count > 0:
            self.logger.info(f"Removidas {removed_count} entradas antigas do histórico")
        
        return removed_count
