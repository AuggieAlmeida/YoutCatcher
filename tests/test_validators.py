"""
Testes para os validadores da aplicação YoutCatcher.
"""
import pytest
import tempfile
import os
from pathlib import Path

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.validators import (
    URLValidator,
    PathValidator,
    ConfigValidator,
    Validator,
    ValidationError
)


class TestURLValidator:
    """Testes para o validador de URLs."""
    
    def setup_method(self):
        """Configuração para cada teste."""
        self.validator = URLValidator()
    
    def test_valid_youtube_urls(self):
        """Testa URLs válidas do YouTube."""
        valid_urls = [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.youtube.com/embed/dQw4w9WgXcQ",
            "https://www.youtube.com/v/dQw4w9WgXcQ",
            "https://www.youtube.com/shorts/dQw4w9WgXcQ",
            "youtube.com/watch?v=dQw4w9WgXcQ",
            "youtu.be/dQw4w9WgXcQ"
        ]
        
        for url in valid_urls:
            assert self.validator.is_youtube_url(url), f"URL deveria ser válida: {url}"
    
    def test_invalid_urls(self):
        """Testa URLs inválidas."""
        invalid_urls = [
            "",
            "not_a_url",
            "https://www.google.com",
            "https://www.youtube.com/watch?v=invalid",
            "https://www.youtube.com/watch",
            None
        ]
        
        for url in invalid_urls:
            assert not self.validator.is_youtube_url(url), f"URL deveria ser inválida: {url}"
    
    def test_extract_video_id(self):
        """Testa extração de ID do vídeo."""
        test_cases = [
            ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("invalid_url", None)
        ]
        
        for url, expected_id in test_cases:
            result = self.validator.extract_video_id(url)
            assert result == expected_id, f"ID extraído incorreto para {url}"
    
    def test_validate_url(self):
        """Testa validação completa de URL."""
        # URL válida
        is_valid, error = self.validator.validate_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        assert is_valid
        assert error is None
        
        # URL inválida
        is_valid, error = self.validator.validate_url("invalid_url")
        assert not is_valid
        assert error is not None
        
        # URL vazia
        is_valid, error = self.validator.validate_url("")
        assert not is_valid
        assert "vazia" in error


class TestPathValidator:
    """Testes para o validador de caminhos."""
    
    def setup_method(self):
        """Configuração para cada teste."""
        self.validator = PathValidator()
    
    def test_validate_output_path(self):
        """Testa validação de caminho de saída."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Caminho válido
            valid_path = os.path.join(temp_dir, "video.mp4")
            is_valid, error = self.validator.validate_output_path(valid_path)
            assert is_valid
            assert error is None
            
            # Caminho vazio
            is_valid, error = self.validator.validate_output_path("")
            assert not is_valid
            assert "vazio" in error
            
            # Caminho inválido (diretório pai não existe e não pode ser criado)
            invalid_path = "/root/nonexistent/video.mp4"
            is_valid, error = self.validator.validate_output_path(invalid_path)
            assert not is_valid
            assert error is not None
    
    def test_validate_directory(self):
        """Testa validação de diretório."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Diretório válido
            is_valid, error = self.validator.validate_directory(temp_dir)
            assert is_valid
            assert error is None
            
            # Diretório que não existe (deve ser criado)
            new_dir = os.path.join(temp_dir, "new_dir")
            is_valid, error = self.validator.validate_directory(new_dir)
            assert is_valid
            assert error is None
            assert os.path.exists(new_dir)
    
    def test_sanitize_filename(self):
        """Testa sanitização de nome de arquivo."""
        test_cases = [
            ("normal_file.mp4", "normal_file.mp4"),
            ("file with spaces.mp4", "file with spaces.mp4"),
            ("file<with>invalid:chars.mp4", "file_with_invalid_chars.mp4"),
            ("", "video"),
            ("   ", "video"),
            ("...hidden_file.mp4", "hidden_file.mp4"),
            ("a" * 300, "a" * 200)  # Limita tamanho
        ]
        
        for input_name, expected in test_cases:
            result = self.validator.sanitize_filename(input_name)
            assert result == expected, f"Sanitização incorreta para '{input_name}'"


class TestConfigValidator:
    """Testes para o validador de configurações."""
    
    def setup_method(self):
        """Configuração para cada teste."""
        self.validator = ConfigValidator()
    
    def test_validate_quality_option(self):
        """Testa validação de opção de qualidade."""
        # Qualidades válidas
        valid_qualities = ["high_quality", "medium_quality", "audio_only"]
        for quality in valid_qualities:
            is_valid, error = self.validator.validate_quality_option(quality)
            assert is_valid
            assert error is None
        
        # Qualidade inválida
        is_valid, error = self.validator.validate_quality_option("invalid_quality")
        assert not is_valid
        assert error is not None
        
        # Qualidade vazia
        is_valid, error = self.validator.validate_quality_option("")
        assert not is_valid
        assert "vazia" in error
    
    def test_validate_theme_option(self):
        """Testa validação de opção de tema."""
        # Temas válidos
        valid_themes = ["light", "dark", "system"]
        for theme in valid_themes:
            is_valid, error = self.validator.validate_theme_option(theme)
            assert is_valid
            assert error is None
        
        # Tema inválido
        is_valid, error = self.validator.validate_theme_option("invalid_theme")
        assert not is_valid
        assert error is not None


class TestValidator:
    """Testes para o validador principal."""
    
    def setup_method(self):
        """Configuração para cada teste."""
        self.validator = Validator()
    
    def test_validate_download_request(self):
        """Testa validação de requisição de download."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Requisição válida
            is_valid, error = self.validator.validate_download_request(
                "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                os.path.join(temp_dir, "video.mp4"),
                "high_quality"
            )
            assert is_valid
            assert error is None
            
            # URL inválida
            is_valid, error = self.validator.validate_download_request(
                "invalid_url",
                os.path.join(temp_dir, "video.mp4"),
                "high_quality"
            )
            assert not is_valid
            assert "URL inválida" in error
            
            # Caminho inválido
            is_valid, error = self.validator.validate_download_request(
                "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "",
                "high_quality"
            )
            assert not is_valid
            assert "Caminho inválido" in error
            
            # Qualidade inválida
            is_valid, error = self.validator.validate_download_request(
                "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                os.path.join(temp_dir, "video.mp4"),
                "invalid_quality"
            )
            assert not is_valid
            assert "Qualidade inválida" in error
    
    def test_validate_and_sanitize_filename(self):
        """Testa validação e sanitização de nome de arquivo."""
        result = self.validator.validate_and_sanitize_filename("test<file>.mp4")
        assert result == "test_file_.mp4"  # O regex substitui < e > por _
        
        result = self.validator.validate_and_sanitize_filename("")
        assert result == "video"
