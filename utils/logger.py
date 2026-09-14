"""
Configuração de logging para a aplicação YoutCatcher.
"""
import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime
from typing import Optional


class YoutCatcherLogger:
    """Logger customizado para a aplicação YoutCatcher."""
    
    def __init__(self, name: str = "YoutCatcher", log_dir: str = "logs"):
        """
        Inicializa o logger.
        
        Args:
            name: Nome do logger
            log_dir: Diretório para salvar os logs
        """
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        self._logger = logging.getLogger(name)
        self._setup_logger()
    
    def _setup_logger(self):
        """Configura o logger com handlers e formatters."""
        # Remove handlers existentes para evitar duplicação
        self._logger.handlers.clear()
        
        # Define o nível de log
        self._logger.setLevel(logging.INFO)
        
        # Formatter para logs
        formatter = logging.Formatter(
            fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Handler para arquivo com rotação
        log_file = self.log_dir / "app.log"
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        
        # Handler para console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Adiciona os handlers
        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)
    
    def get_logger(self) -> logging.Logger:
        """Retorna o logger configurado."""
        return self._logger
    
    def log_download_start(self, url: str, quality: str):
        """Log para início de download."""
        self._logger.info(f"Iniciando download - URL: {url}, Qualidade: {quality}")
    
    def log_download_progress(self, url: str, percent: float):
        """Log para progresso de download."""
        self._logger.info(f"Progresso download - URL: {url}, {percent:.1f}%")
    
    def log_download_success(self, url: str, file_path: str, duration: float):
        """Log para download bem-sucedido."""
        self._logger.info(
            f"Download concluído - URL: {url}, "
            f"Arquivo: {file_path}, "
            f"Duração: {duration:.2f}s"
        )
    
    def log_download_error(self, url: str, error: str):
        """Log para erro de download."""
        self._logger.error(f"Erro no download - URL: {url}, Erro: {error}")
    
    def log_validation_error(self, url: str, error: str):
        """Log para erro de validação."""
        self._logger.warning(f"Erro de validação - URL: {url}, Erro: {error}")
    
    def log_app_start(self):
        """Log para início da aplicação."""
        self._logger.info("=== YoutCatcher iniciado ===")
    
    def log_app_shutdown(self):
        """Log para encerramento da aplicação."""
        self._logger.info("=== YoutCatcher encerrado ===")
    
    def log_config_loaded(self, config_path: str):
        """Log para configuração carregada."""
        self._logger.info(f"Configuração carregada: {config_path}")
    
    def log_config_error(self, config_path: str, error: str):
        """Log para erro ao carregar configuração."""
        self._logger.error(f"Erro ao carregar configuração {config_path}: {error}")


# Instância global do logger
_logger_instance: Optional[YoutCatcherLogger] = None


def get_logger(name: str = "YoutCatcher") -> logging.Logger:
    """
    Retorna uma instância do logger.
    
    Args:
        name: Nome do logger
        
    Returns:
        Instância do logger
    """
    global _logger_instance
    
    if _logger_instance is None:
        _logger_instance = YoutCatcherLogger(name)
    
    return _logger_instance.get_logger()


def setup_logger(log_dir: str = "logs") -> YoutCatcherLogger:
    """
    Configura o logger global.
    
    Args:
        log_dir: Diretório para salvar os logs
        
    Returns:
        Instância do logger configurado
    """
    global _logger_instance
    
    _logger_instance = YoutCatcherLogger(log_dir=log_dir)
    return _logger_instance



def log_function_call(func_name: str, **kwargs):
    """
    Decorator para logar chamadas de função.
    
    Args:
        func_name: Nome da função
        **kwargs: Argumentos da função
    """
    logger = get_logger()
    args_str = ", ".join([f"{k}={v}" for k, v in kwargs.items()])
    logger.debug(f"Chamando {func_name}({args_str})")


def log_exception(func_name: str, exception: Exception):
    """
    Log de exceções.
    
    Args:
        func_name: Nome da função onde ocorreu a exceção
        exception: Exceção capturada
    """
    logger = get_logger()
    logger.error(f"Exceção em {func_name}: {str(exception)}", exc_info=True)


# Funções de conveniência para diferentes níveis de log
def log_info(message: str):
    """Log de informação."""
    get_logger().info(message)


def log_warning(message: str):
    """Log de aviso."""
    get_logger().warning(message)


def log_error(message: str):
    """Log de erro."""
    get_logger().error(message)


def log_debug(message: str):
    """Log de debug."""
    get_logger().debug(message)
