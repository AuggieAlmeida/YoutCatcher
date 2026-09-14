"""
Testes para os modelos da aplicação YoutCatcher.
"""
import pytest
from datetime import datetime
from pathlib import Path
import tempfile
import json

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from model.video_model import (
    VideoInfo,
    DownloadRequest,
    DownloadResult,
    QualityOption,
    VideoModel
)
from model.history_model import (
    HistoryEntry,
    HistoryModel
)


class TestVideoInfo:
    """Testes para VideoInfo."""
    
    def test_video_info_creation(self):
        """Testa criação de VideoInfo."""
        video = VideoInfo(
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            title="Test Video",
            duration=180,
            thumbnail_url="https://example.com/thumb.jpg",
            uploader="Test User",
            upload_date="20231201",
            view_count=1000000,
            description="Test description"
        )
        
        assert video.url == "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert video.title == "Test Video"
        assert video.duration == 180
        assert video.thumbnail_url == "https://example.com/thumb.jpg"
        assert video.uploader == "Test User"
        assert video.upload_date == "20231201"
        assert video.view_count == 1000000
        assert video.description == "Test description"
    
    def test_video_info_validation(self):
        """Testa validação de VideoInfo."""
        # URL e título obrigatórios
        with pytest.raises(ValueError):
            VideoInfo(url="", title="Test")
        
        with pytest.raises(ValueError):
            VideoInfo(url="https://example.com", title="")
        
        with pytest.raises(ValueError):
            VideoInfo(url="", title="")


class TestDownloadRequest:
    """Testes para DownloadRequest."""
    
    def test_download_request_creation(self):
        """Testa criação de DownloadRequest."""
        video_info = VideoInfo(
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            title="Test Video"
        )
        
        request = DownloadRequest(
            video_info=video_info,
            quality=QualityOption.HIGH_QUALITY,
            output_path="/path/to/video.mp4"
        )
        
        assert request.video_info == video_info
        assert request.quality == QualityOption.HIGH_QUALITY
        assert request.output_path == "/path/to/video.mp4"
        assert request.requested_at is not None
        assert isinstance(request.requested_at, datetime)
    
    def test_download_request_validation(self):
        """Testa validação de DownloadRequest."""
        video_info = VideoInfo(
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            title="Test Video"
        )
        
        # Caminho de saída obrigatório
        with pytest.raises(ValueError):
            DownloadRequest(
                video_info=video_info,
                quality=QualityOption.HIGH_QUALITY,
                output_path=""
            )


class TestDownloadResult:
    """Testes para DownloadResult."""
    
    def test_download_result_success(self):
        """Testa DownloadResult bem-sucedido."""
        result = DownloadResult(
            success=True,
            file_path="/path/to/video.mp4",
            file_size=1024000,
            download_duration=30.5
        )
        
        assert result.success is True
        assert result.file_path == "/path/to/video.mp4"
        assert result.file_size == 1024000
        assert result.download_duration == 30.5
        assert result.error_message is None
        assert result.completed_at is not None
        assert isinstance(result.completed_at, datetime)
    
    def test_download_result_failure(self):
        """Testa DownloadResult com falha."""
        result = DownloadResult(
            success=False,
            error_message="Network error"
        )
        
        assert result.success is False
        assert result.error_message == "Network error"
        assert result.file_path is None
        assert result.file_size is None
        assert result.download_duration is None
        assert result.completed_at is not None
    
    def test_download_result_validation(self):
        """Testa validação de DownloadResult."""
        # Download bem-sucedido deve ter caminho de arquivo
        with pytest.raises(ValueError):
            DownloadResult(success=True, file_path=None)
        
        # Download falhado deve ter mensagem de erro
        with pytest.raises(ValueError):
            DownloadResult(success=False, error_message=None)


class TestVideoModel:
    """Testes para VideoModel."""
    
    def setup_method(self):
        """Configuração para cada teste."""
        self.model = VideoModel()
    
    def test_video_model_initial_state(self):
        """Testa estado inicial do VideoModel."""
        assert not self.model.has_video_info()
        assert not self.model.has_download_request()
        assert not self.model.has_download_result()
        assert not self.model.is_download_successful()
    
    def test_video_model_setters(self):
        """Testa setters do VideoModel."""
        video_info = VideoInfo(
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            title="Test Video"
        )
        
        self.model.video_info = video_info
        assert self.model.has_video_info()
        assert self.model.video_info == video_info
        
        request = DownloadRequest(
            video_info=video_info,
            quality=QualityOption.HIGH_QUALITY,
            output_path="/path/to/video.mp4"
        )
        
        self.model.download_request = request
        assert self.model.has_download_request()
        assert self.model.download_request == request
        
        result = DownloadResult(
            success=True,
            file_path="/path/to/video.mp4"
        )
        
        self.model.download_result = result
        assert self.model.has_download_result()
        assert self.model.download_result == result
        assert self.model.is_download_successful()
    
    def test_video_model_clear(self):
        """Testa limpeza do VideoModel."""
        video_info = VideoInfo(
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            title="Test Video"
        )
        
        self.model.video_info = video_info
        self.model.clear()
        
        assert not self.model.has_video_info()
        assert not self.model.has_download_request()
        assert not self.model.has_download_result()
    
    def test_get_download_summary(self):
        """Testa obtenção de resumo do download."""
        # Sem download
        summary = self.model.get_download_summary()
        assert summary["status"] == "no_download"
        
        # Download bem-sucedido
        result = DownloadResult(
            success=True,
            file_path="/path/to/video.mp4",
            file_size=1024000,
            download_duration=30.5
        )
        self.model.download_result = result
        
        summary = self.model.get_download_summary()
        assert summary["status"] == "success"
        assert summary["file_path"] == "/path/to/video.mp4"
        assert summary["file_size"] == 1024000
        assert summary["download_duration"] == 30.5
        
        # Download com falha
        result = DownloadResult(
            success=False,
            error_message="Network error"
        )
        self.model.download_result = result
        
        summary = self.model.get_download_summary()
        assert summary["status"] == "error"
        assert summary["error_message"] == "Network error"


class TestHistoryEntry:
    """Testes para HistoryEntry."""
    
    def test_history_entry_creation(self):
        """Testa criação de HistoryEntry."""
        entry = HistoryEntry(
            id="test-id",
            video_title="Test Video",
            video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            quality="high_quality",
            file_path="/path/to/video.mp4",
            file_size=1024000,
            download_duration=30.5,
            downloaded_at=datetime.now(),
            success=True
        )
        
        assert entry.id == "test-id"
        assert entry.video_title == "Test Video"
        assert entry.video_url == "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert entry.quality == "high_quality"
        assert entry.file_path == "/path/to/video.mp4"
        assert entry.file_size == 1024000
        assert entry.download_duration == 30.5
        assert entry.success is True
        assert entry.error_message is None
    
    def test_history_entry_to_dict(self):
        """Testa conversão para dicionário."""
        entry = HistoryEntry(
            id="test-id",
            video_title="Test Video",
            video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            quality="high_quality",
            file_path="/path/to/video.mp4",
            file_size=1024000,
            download_duration=30.5,
            downloaded_at=datetime.now(),
            success=True
        )
        
        data = entry.to_dict()
        assert isinstance(data, dict)
        assert data["id"] == "test-id"
        assert data["video_title"] == "Test Video"
        assert "downloaded_at" in data
        assert isinstance(data["downloaded_at"], str)
    
    def test_history_entry_from_dict(self):
        """Testa criação a partir de dicionário."""
        data = {
            "id": "test-id",
            "video_title": "Test Video",
            "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "quality": "high_quality",
            "file_path": "/path/to/video.mp4",
            "file_size": 1024000,
            "download_duration": 30.5,
            "downloaded_at": datetime.now().isoformat(),
            "success": True,
            "error_message": None
        }
        
        entry = HistoryEntry.from_dict(data)
        assert entry.id == "test-id"
        assert entry.video_title == "Test Video"
        assert isinstance(entry.downloaded_at, datetime)


class TestHistoryModel:
    """Testes para HistoryModel."""
    
    def setup_method(self):
        """Configuração para cada teste."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        self.history_model = HistoryModel(self.temp_file.name)
    
    def teardown_method(self):
        """Limpeza após cada teste."""
        Path(self.temp_file.name).unlink(missing_ok=True)
    
    def test_history_model_initial_state(self):
        """Testa estado inicial do HistoryModel."""
        entries = self.history_model.get_all_entries()
        assert len(entries) == 0
    
    def test_add_entry(self):
        """Testa adição de entrada."""
        entry = HistoryEntry(
            id="test-id",
            video_title="Test Video",
            video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            quality="high_quality",
            file_path="/path/to/video.mp4",
            file_size=1024000,
            download_duration=30.5,
            downloaded_at=datetime.now(),
            success=True
        )
        
        self.history_model.add_entry(entry)
        
        entries = self.history_model.get_all_entries()
        assert len(entries) == 1
        assert entries[0].id == "test-id"
    
    def test_get_recent_entries(self):
        """Testa obtenção de entradas recentes."""
        # Adiciona algumas entradas
        for i in range(5):
            entry = HistoryEntry(
                id=f"test-id-{i}",
                video_title=f"Test Video {i}",
                video_url=f"https://www.youtube.com/watch?v=test{i}",
                quality="high_quality",
                file_path=f"/path/to/video{i}.mp4",
                file_size=1024000,
                download_duration=30.5,
                downloaded_at=datetime.now(),
                success=True
            )
            self.history_model.add_entry(entry)
        
        recent = self.history_model.get_recent_entries(3)
        assert len(recent) == 3
    
    def test_clear_history(self):
        """Testa limpeza do histórico."""
        # Adiciona uma entrada
        entry = HistoryEntry(
            id="test-id",
            video_title="Test Video",
            video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            quality="high_quality",
            file_path="/path/to/video.mp4",
            file_size=1024000,
            download_duration=30.5,
            downloaded_at=datetime.now(),
            success=True
        )
        self.history_model.add_entry(entry)
        
        # Limpa o histórico
        self.history_model.clear_history()
        
        entries = self.history_model.get_all_entries()
        assert len(entries) == 0
    
    def test_remove_entry(self):
        """Testa remoção de entrada."""
        entry = HistoryEntry(
            id="test-id",
            video_title="Test Video",
            video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            quality="high_quality",
            file_path="/path/to/video.mp4",
            file_size=1024000,
            download_duration=30.5,
            downloaded_at=datetime.now(),
            success=True
        )
        self.history_model.add_entry(entry)
        
        # Remove a entrada
        success = self.history_model.remove_entry("test-id")
        assert success is True
        
        entries = self.history_model.get_all_entries()
        assert len(entries) == 0
        
        # Tenta remover entrada inexistente
        success = self.history_model.remove_entry("nonexistent-id")
        assert success is False
    
    def test_get_statistics(self):
        """Testa obtenção de estatísticas."""
        # Adiciona algumas entradas
        for i in range(3):
            entry = HistoryEntry(
                id=f"test-id-{i}",
                video_title=f"Test Video {i}",
                video_url=f"https://www.youtube.com/watch?v=test{i}",
                quality="high_quality",
                file_path=f"/path/to/video{i}.mp4",
                file_size=1024000,
                download_duration=30.5,
                downloaded_at=datetime.now(),
                success=True
            )
            self.history_model.add_entry(entry)
        
        stats = self.history_model.get_statistics()
        assert stats["total_downloads"] == 3
        assert stats["successful_downloads"] == 3
        assert stats["failed_downloads"] == 0
        assert stats["success_rate"] == 100.0
        assert stats["total_size"] == 3 * 1024000
