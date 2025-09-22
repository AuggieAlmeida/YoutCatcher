"""
Modelo para representar informações de vídeos do YouTube.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum
import os
from pathlib import Path


class QualityOption(Enum):
    """Opções de qualidade disponíveis para download."""
    HIGH_QUALITY = "high_quality"
    MEDIUM_QUALITY = "medium_quality"
    AUDIO_ONLY = "audio_only"


@dataclass
class VideoInfo:
    """Informações básicas de um vídeo do YouTube."""
    url: str
    title: str
    duration: Optional[int] = None  # em segundos
    thumbnail_url: Optional[str] = None
    uploader: Optional[str] = None
    upload_date: Optional[str] = None
    view_count: Optional[int] = None
    description: Optional[str] = None
    
    def __post_init__(self):
        """Validação pós-inicialização."""
        if not self.url or not self.title:
            raise ValueError("URL e título são obrigatórios")


@dataclass
class DownloadRequest:
    """Representa uma requisição de download."""
    video_info: VideoInfo
    quality: QualityOption
    output_path: str
    requested_at: datetime = None
    
    def __post_init__(self):
        """Validação pós-inicialização."""
        if self.requested_at is None:
            self.requested_at = datetime.now()
        
        if not self.output_path:
            raise ValueError("Caminho de saída é obrigatório")


@dataclass
class DownloadResult:
    """Resultado de um download."""
    success: bool
    file_path: Optional[str] = None
    error_message: Optional[str] = None
    file_size: Optional[int] = None  # em bytes
    download_duration: Optional[float] = None  # em segundos
    completed_at: datetime = None
    
    def __post_init__(self):
        """Validação pós-inicialização."""
        if self.completed_at is None:
            self.completed_at = datetime.now()
        
        if self.success and not self.file_path:
            raise ValueError("Download bem-sucedido deve ter um caminho de arquivo")
        
        if not self.success and not self.error_message:
            raise ValueError("Download falhado deve ter uma mensagem de erro")


class VideoModel:
    """Modelo principal para gerenciar informações de vídeos."""
    
    def __init__(self):
        self._video_info: Optional[VideoInfo] = None
        self._download_request: Optional[DownloadRequest] = None
        self._download_result: Optional[DownloadResult] = None
        self.default_download_dir = self.get_videos_dir()

    @staticmethod
    def get_videos_dir() -> Path:
        """
        Get system's default videos directory and create YoutCatcher folder inside it.
        Returns:
            Path: Path to YoutCatcher directory within system's videos folder
        """
        try:
            # Get system-specific videos directory
            if os.name == 'nt':  # Windows
                videos_dir = Path(os.path.join(os.path.expanduser('~'), 'Videos'))
            elif os.name == 'darwin':  # macOS
                videos_dir = Path(os.path.join(os.path.expanduser('~'), 'Movies'))
            else:  # Linux/Unix
                videos_dir = Path(os.path.join(os.path.expanduser('~'), 'Videos'))
            
            # Create YoutCatcher directory inside system's videos folder
            yout_dir = videos_dir / 'YoutCatcher'
            yout_dir.mkdir(parents=True, exist_ok=True)
            
            return yout_dir
            
        except Exception as e:
            # Fallback to YoutCatcher in home directory if there's an error
            fallback_dir = Path.home() / 'YoutCatcher'
            fallback_dir.mkdir(parents=True, exist_ok=True)
            return fallback_dir
    
    @property
    def video_info(self) -> Optional[VideoInfo]:
        """Retorna as informações do vídeo atual."""
        return self._video_info
    
    @video_info.setter
    def video_info(self, value: VideoInfo):
        """Define as informações do vídeo."""
        self._video_info = value
    
    @property
    def download_request(self) -> Optional[DownloadRequest]:
        """Retorna a requisição de download atual."""
        return self._download_request
    
    @download_request.setter
    def download_request(self, value: DownloadRequest):
        """Define a requisição de download."""
        self._download_request = value
    
    @property
    def download_result(self) -> Optional[DownloadResult]:
        """Retorna o resultado do download."""
        return self._download_result
    
    @download_result.setter
    def download_result(self, value: DownloadResult):
        """Define o resultado do download."""
        self._download_result = value
    
    def clear(self):
        """Limpa todos os dados do modelo."""
        self._video_info = None
        self._download_request = None
        self._download_result = None
    
    def has_video_info(self) -> bool:
        """Verifica se há informações de vídeo carregadas."""
        return self._video_info is not None
    
    def has_download_request(self) -> bool:
        """Verifica se há uma requisição de download."""
        return self._download_request is not None
    
    def has_download_result(self) -> bool:
        """Verifica se há um resultado de download."""
        return self._download_result is not None
    
    def is_download_successful(self) -> bool:
        """Verifica se o último download foi bem-sucedido."""
        return (self._download_result is not None and 
                self._download_result.success)
    
    def get_download_summary(self) -> Dict[str, Any]:
        """Retorna um resumo do download atual."""
        if not self._download_result:
            return {"status": "no_download"}
        
        summary = {
            "status": "success" if self._download_result.success else "error",
            "completed_at": self._download_result.completed_at.isoformat()
        }
        
        if self._download_result.success:
            summary.update({
                "file_path": self._download_result.file_path,
                "file_size": self._download_result.file_size,
                "download_duration": self._download_result.download_duration
            })
        else:
            summary["error_message"] = self._download_result.error_message
        
        return summary
