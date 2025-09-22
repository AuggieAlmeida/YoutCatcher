"""
Modelo para gerenciar histórico de downloads.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

from .video_model import VideoInfo, DownloadResult, QualityOption


@dataclass
class HistoryEntry:
    """Entrada do histórico de downloads."""
    id: str
    video_title: str
    video_url: str
    quality: str
    file_path: str
    file_size: Optional[int]
    download_duration: Optional[float]
    downloaded_at: datetime
    success: bool
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte a entrada para dicionário."""
        data = asdict(self)
        data['downloaded_at'] = self.downloaded_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'HistoryEntry':
        """Cria uma entrada a partir de um dicionário."""
        data['downloaded_at'] = datetime.fromisoformat(data['downloaded_at'])
        return cls(**data)
    
    @classmethod
    def from_download_result(
        cls, 
        video_info: VideoInfo, 
        quality: QualityOption, 
        result: DownloadResult,
        file_path: str
    ) -> 'HistoryEntry':
        """Cria uma entrada a partir do resultado de um download."""
        import uuid
        
        return cls(
            id=str(uuid.uuid4()),
            video_title=video_info.title,
            video_url=video_info.url,
            quality=quality.value,
            file_path=file_path,
            file_size=result.file_size,
            download_duration=result.download_duration,
            downloaded_at=result.completed_at,
            success=result.success,
            error_message=result.error_message
        )


class HistoryModel:
    """Modelo para gerenciar histórico de downloads."""
    
    def __init__(self, history_file: str = "downloads_history.json"):
        """
        Inicializa o modelo de histórico.
        
        Args:
            history_file: Caminho para o arquivo de histórico
        """
        self.history_file = Path(history_file)
        self._entries: List[HistoryEntry] = []
        self._load_history()
    
    def _load_history(self):
        """Carrega o histórico do arquivo JSON."""
        if not self.history_file.exists():
            self._entries = []
            return
        
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._entries = [
                    HistoryEntry.from_dict(entry) for entry in data
                ]
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            # Se houver erro ao carregar, inicia com lista vazia
            self._entries = []
            print(f"Erro ao carregar histórico: {e}")
    
    def _save_history(self):
        """Salva o histórico no arquivo JSON."""
        try:
            # Garante que o diretório existe
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            
            data = [entry.to_dict() for entry in self._entries]
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erro ao salvar histórico: {e}")
    
    def add_entry(self, entry: HistoryEntry):
        """
        Adiciona uma nova entrada ao histórico.
        
        Args:
            entry: Entrada do histórico a ser adicionada
        """
        self._entries.append(entry)
        # Mantém apenas os últimos 100 downloads
        if len(self._entries) > 100:
            self._entries = self._entries[-100:]
        self._save_history()
    
    def get_all_entries(self) -> List[HistoryEntry]:
        """Retorna todas as entradas do histórico."""
        return self._entries.copy()
    
    def get_recent_entries(self, limit: int = 10) -> List[HistoryEntry]:
        """
        Retorna as entradas mais recentes.
        
        Args:
            limit: Número máximo de entradas a retornar
            
        Returns:
            Lista das entradas mais recentes
        """
        return sorted(
            self._entries, 
            key=lambda x: x.downloaded_at, 
            reverse=True
        )[:limit]
    
    def get_successful_downloads(self) -> List[HistoryEntry]:
        """Retorna apenas os downloads bem-sucedidos."""
        return [entry for entry in self._entries if entry.success]
    
    def get_failed_downloads(self) -> List[HistoryEntry]:
        """Retorna apenas os downloads que falharam."""
        return [entry for entry in self._entries if not entry.success]
    
    def get_entries_by_quality(self, quality: QualityOption) -> List[HistoryEntry]:
        """
        Retorna entradas filtradas por qualidade.
        
        Args:
            quality: Qualidade a filtrar
            
        Returns:
            Lista de entradas com a qualidade especificada
        """
        return [
            entry for entry in self._entries 
            if entry.quality == quality.value
        ]
    
    def get_entries_by_date_range(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[HistoryEntry]:
        """
        Retorna entradas dentro de um intervalo de datas.
        
        Args:
            start_date: Data de início
            end_date: Data de fim
            
        Returns:
            Lista de entradas no intervalo especificado
        """
        return [
            entry for entry in self._entries
            if start_date <= entry.downloaded_at <= end_date
        ]
    
    def clear_history(self):
        """Limpa todo o histórico."""
        self._entries = []
        self._save_history()
    
    def remove_entry(self, entry_id: str) -> bool:
        """
        Remove uma entrada específica do histórico.
        
        Args:
            entry_id: ID da entrada a ser removida
            
        Returns:
            True se a entrada foi removida, False caso contrário
        """
        original_count = len(self._entries)
        self._entries = [entry for entry in self._entries if entry.id != entry_id]
        
        if len(self._entries) < original_count:
            self._save_history()
            return True
        return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas do histórico."""
        if not self._entries:
            return {
                "total_downloads": 0,
                "successful_downloads": 0,
                "failed_downloads": 0,
                "success_rate": 0.0,
                "total_size": 0,
                "average_duration": 0.0
            }
        
        successful = self.get_successful_downloads()
        failed = self.get_failed_downloads()
        
        total_size = sum(
            entry.file_size for entry in successful 
            if entry.file_size is not None
        )
        
        durations = [
            entry.download_duration for entry in successful 
            if entry.download_duration is not None
        ]
        
        return {
            "total_downloads": len(self._entries),
            "successful_downloads": len(successful),
            "failed_downloads": len(failed),
            "success_rate": len(successful) / len(self._entries) * 100,
            "total_size": total_size,
            "average_duration": sum(durations) / len(durations) if durations else 0.0
        }
    
    def search_entries(self, query: str) -> List[HistoryEntry]:
        """
        Busca entradas por título do vídeo.
        
        Args:
            query: Termo de busca
            
        Returns:
            Lista de entradas que correspondem à busca
        """
        query_lower = query.lower()
        return [
            entry for entry in self._entries
            if query_lower in entry.video_title.lower()
        ]
