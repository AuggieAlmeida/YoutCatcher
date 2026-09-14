"""
Validadores para a aplicação YoutCatcher.
"""
import re
import os
from pathlib import Path
from urllib.parse import urlparse
from typing import Optional, List, Tuple

from .logger import get_logger


class ValidationError(Exception):
    """Exceção para erros de validação."""
    pass


class URLValidator:
    """Validador de URLs do YouTube."""
    
    # Padrões de URLs do YouTube
    YOUTUBE_PATTERNS = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/shorts/([a-zA-Z0-9_-]{11})',
    ]
    
    def __init__(self):
        self.logger = get_logger()
    
    def is_youtube_url(self, url: str) -> bool:
        """
        Verifica se a URL é do YouTube.
        
        Args:
            url: URL a ser validada
            
        Returns:
            True se for uma URL válida do YouTube
        """
        if not url or not isinstance(url, str):
            return False
        
        url = url.strip()
        if not url:
            return False
        
        for pattern in self.YOUTUBE_PATTERNS:
            if re.match(pattern, url):
                return True
        
        return False
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """
        Extrai o ID do vídeo de uma URL do YouTube.
        
        Args:
            url: URL do YouTube
            
        Returns:
            ID do vídeo ou None se não encontrado
        """
        if not self.is_youtube_url(url):
            return None
        
        for pattern in self.YOUTUBE_PATTERNS:
            match = re.match(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    def validate_url(self, url: str) -> Tuple[bool, Optional[str]]:
        """
        Valida uma URL do YouTube.
        
        Args:
            url: URL a ser validada
            
        Returns:
            Tupla (é_válida, mensagem_erro)
        """
        if not url:
            return False, "URL não pode estar vazia"
        
        if not isinstance(url, str):
            return False, "URL deve ser uma string"
        
        url = url.strip()
        if not url:
            return False, "URL não pode estar vazia"
        
        # Verifica se é uma URL válida
        try:
            parsed = urlparse(url)
            if not parsed.scheme and not url.startswith('youtube.com') and not url.startswith('youtu.be'):
                # Adiciona https:// se não tiver esquema
                url = f"https://{url}"
                parsed = urlparse(url)
        except Exception:
            return False, "URL inválida"
        
        # Verifica se é do YouTube
        if not self.is_youtube_url(url):
            return False, "URL deve ser do YouTube"
        
        # Verifica se tem ID de vídeo válido
        video_id = self.extract_video_id(url)
        if not video_id:
            return False, "Não foi possível extrair o ID do vídeo"
        
        if len(video_id) != 11:
            return False, "ID do vídeo deve ter 11 caracteres"
        
        return True, None


class PathValidator:
    """Validador de caminhos de arquivo."""
    
    def __init__(self):
        self.logger = get_logger()
    
    def validate_output_path(self, path: str) -> Tuple[bool, Optional[str]]:
        """
        Valida um caminho de saída.
        
        Args:
            path: Caminho a ser validado
            
        Returns:
            Tupla (é_válido, mensagem_erro)
        """
        if not path:
            return False, "Caminho não pode estar vazio"
        
        if not isinstance(path, str):
            return False, "Caminho deve ser uma string"
        
        path = path.strip()
        if not path:
            return False, "Caminho não pode estar vazio"
        
        try:
            path_obj = Path(path)
            
            # Verifica se o diretório pai existe ou pode ser criado
            parent = path_obj.parent
            if not parent.exists():
                try:
                    parent.mkdir(parents=True, exist_ok=True)
                except PermissionError:
                    return False, "Sem permissão para criar o diretório"
                except Exception as e:
                    return False, f"Erro ao criar diretório: {str(e)}"
            
            # Verifica se o diretório pai é gravável
            if not os.access(parent, os.W_OK):
                return False, "Sem permissão de escrita no diretório"
            
            return True, None
            
        except Exception as e:
            return False, f"Erro ao validar caminho: {str(e)}"
    
    def validate_directory(self, path: str) -> Tuple[bool, Optional[str]]:
        """
        Valida um diretório.
        
        Args:
            path: Caminho do diretório
            
        Returns:
            Tupla (é_válido, mensagem_erro)
        """
        if not path:
            return False, "Caminho não pode estar vazio"
        
        try:
            path_obj = Path(path)
            
            # Se não existe, tenta criar
            if not path_obj.exists():
                try:
                    path_obj.mkdir(parents=True, exist_ok=True)
                except PermissionError:
                    return False, "Sem permissão para criar o diretório"
                except Exception as e:
                    return False, f"Erro ao criar diretório: {str(e)}"
            
            # Verifica se é um diretório
            if not path_obj.is_dir():
                return False, "Caminho deve ser um diretório"
            
            # Verifica permissão de escrita
            if not os.access(path_obj, os.W_OK):
                return False, "Sem permissão de escrita no diretório"
            
            return True, None
            
        except Exception as e:
            return False, f"Erro ao validar diretório: {str(e)}"
    
    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitiza um nome de arquivo removendo caracteres inválidos.
        
        Args:
            filename: Nome do arquivo
            
        Returns:
            Nome sanitizado
        """
        if not filename:
            return "video"
        
        # Caracteres inválidos no Windows/Linux/Mac
        invalid_chars = r'[<>:"/\\|?*]'
        sanitized = re.sub(invalid_chars, '_', filename)
        
        # Remove espaços no início e fim
        sanitized = sanitized.strip()
        
        # Remove pontos no início (arquivos ocultos)
        sanitized = sanitized.lstrip('.')
        
        # Limita o tamanho
        if len(sanitized) > 200:
            sanitized = sanitized[:200]
        
        # Se ficou vazio, usa um nome padrão
        if not sanitized:
            sanitized = "video"
        
        return sanitized


class ConfigValidator:
    """Validador de configurações."""
    
    def __init__(self):
        self.logger = get_logger()
    
    def validate_quality_option(self, quality: str) -> Tuple[bool, Optional[str]]:
        """
        Valida uma opção de qualidade.
        
        Args:
            quality: Opção de qualidade
            
        Returns:
            Tupla (é_válida, mensagem_erro)
        """
        valid_qualities = ["high_quality", "medium_quality", "audio_only"]
        
        if not quality:
            return False, "Qualidade não pode estar vazia"
        
        if quality not in valid_qualities:
            return False, f"Qualidade deve ser uma das opções: {', '.join(valid_qualities)}"
        
        return True, None
    
    def validate_theme_option(self, theme: str) -> Tuple[bool, Optional[str]]:
        """
        Valida uma opção de tema.
        
        Args:
            theme: Opção de tema
            
        Returns:
            Tupla (é_válida, mensagem_erro)
        """
        valid_themes = ["light", "dark", "system"]
        
        if not theme:
            return False, "Tema não pode estar vazio"
        
        if theme not in valid_themes:
            return False, f"Tema deve ser uma das opções: {', '.join(valid_themes)}"
        
        return True, None


class Validator:
    """Classe principal de validação."""
    
    def __init__(self):
        self.url_validator = URLValidator()
        self.path_validator = PathValidator()
        self.config_validator = ConfigValidator()
        self.logger = get_logger()
    
    def validate_download_request(
        self, 
        url: str, 
        output_path: str, 
        quality: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Valida uma requisição de download completa.
        
        Args:
            url: URL do vídeo
            output_path: Caminho de saída
            quality: Qualidade do download
            
        Returns:
            Tupla (é_válida, mensagem_erro)
        """
        # Valida URL
        is_valid, error = self.url_validator.validate_url(url)
        if not is_valid:
            return False, f"URL inválida: {error}"
        
        # Valida caminho de saída
        is_valid, error = self.path_validator.validate_output_path(output_path)
        if not is_valid:
            return False, f"Caminho inválido: {error}"
        
        # Valida qualidade
        is_valid, error = self.config_validator.validate_quality_option(quality)
        if not is_valid:
            return False, f"Qualidade inválida: {error}"
        
        return True, None
    
    def validate_and_sanitize_filename(self, filename: str) -> str:
        """
        Valida e sanitiza um nome de arquivo.
        
        Args:
            filename: Nome do arquivo
            
        Returns:
            Nome sanitizado
        """
        return self.path_validator.sanitize_filename(filename)


# Instância global do validador
_validator_instance: Optional[Validator] = None


def get_validator() -> Validator:
    """
    Retorna uma instância do validador.
    
    Returns:
        Instância do validador
    """
    global _validator_instance
    
    if _validator_instance is None:
        _validator_instance = Validator()
    
    return _validator_instance
