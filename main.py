#!/usr/bin/env python3
"""
Ponto de entrada principal da aplicação YoutCatcher.
"""

import sys
from pathlib import Path

# Add root directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from model.video_model import VideoModel
from utils.logger import setup_logger, get_logger


MIN_PYTHON = (3, 11)
MAX_PYTHON = (3, 12)


def is_supported_python() -> bool:
    """Return True when the interpreter is supported for desktop runtime."""
    version = sys.version_info
    return (
        version.major == 3
        and MIN_PYTHON[1] <= version.minor <= MAX_PYTHON[1]
    )


def print_python_runtime_error() -> None:
    """Print a clear runtime error before importing GUI dependencies."""
    version = sys.version_info
    print(
        "YoutCatcher precisa de Python 3.11 ou 3.12 para a interface desktop."
    )
    print(
        f"Versão atual: Python {version.major}.{version.minor}.{version.micro}."
    )
    print(
        "Crie o ambiente com ./recreate_venv.sh ou instale Python 3.12 e recrie o venv."
    )


def setup_environment():
    """Configure application environment."""
    # Setup logger first
    setup_logger()
    logger = get_logger()
    
    # Create necessary directories
    directories = ['logs', 'config']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        logger.info(f"Directory created/verified: {directory}")
    
    # Ensure videos directory exists
    try:
        videos_dir = VideoModel.get_videos_dir()
        logger.info(f"Videos directory set to: {videos_dir}")
    except Exception as e:
        logger.error(f"Error setting up videos directory: {e}")
    
    return logger


def main():
    """Main application entry point."""
    if not is_supported_python():
        print_python_runtime_error()
        sys.exit(1)

    try:
        from controller.app_controller import AppController
        from view.main_view import MainView

        logger = setup_environment()
        logger.info("Starting YoutCatcher...")
        
        controller = AppController()
        app = MainView(controller)
        app.title("YoutCatcher")
        app.mainloop()
        
    except Exception as e:
        print(f"Critical error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
