"""
Pacote de modelos da aplicação YoutCatcher.
"""

from .video_model import (
    VideoInfo,
    DownloadRequest,
    DownloadResult,
    QualityOption,
    VideoModel
)

from .history_model import (
    HistoryEntry,
    HistoryModel
)

__all__ = [
    'VideoInfo',
    'DownloadRequest', 
    'DownloadResult',
    'QualityOption',
    'VideoModel',
    'HistoryEntry',
    'HistoryModel'
]
