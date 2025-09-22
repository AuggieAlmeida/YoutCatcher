#!/usr/bin/env python3
"""
Ponto de entrada principal da aplicação YoutCatcher.
"""

import sys
import os
from pathlib import Path

# Add root directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from model.video_model import VideoModel
from view.main_view import MainView
from utils.logger import setup_logger, get_logger
from controller.app_controller import AppController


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
    try:
        logger = setup_environment()
        logger.info("Starting YoutCatcher...")
        
        controller = AppController()
        app = MainView()
        app.title("YoutCatcher")
        app.mainloop()
        
    except Exception as e:
        print(f"Critical error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
