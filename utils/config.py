"""
Configuration management for the Telegram File Converter Bot.
Handles loading and validation of environment variables.
"""

import os
import logging
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for bot settings."""
    
    def __init__(self):
        """Initialize configuration with environment variables."""
        self._validate_required_vars()
        
    @property
    def bot_token(self) -> str:
        """Get the Telegram bot token."""
        token = os.getenv('BOT_TOKEN')
        if not token:
            raise ValueError("BOT_TOKEN environment variable is required")
        return token
    
    @property
    def owner_user_id(self) -> int:
        """Get the owner user ID for admin functions."""
        user_id = os.getenv('OWNER_USER_ID')
        if not user_id:
            raise ValueError("OWNER_USER_ID environment variable is required")
        try:
            return int(user_id)
        except ValueError:
            raise ValueError("OWNER_USER_ID must be a valid integer")
    
    @property
    def max_file_size_mb(self) -> int:
        """Get maximum file size in MB."""
        size = os.getenv('MAX_FILE_SIZE_MB', '2048')
        try:
            return int(size)
        except ValueError:
            return 2048
    
    @property
    def temp_dir(self) -> str:
        """Get temporary directory path."""
        return os.getenv('TEMP_DIR', './temp')
    
    @property
    def log_level(self) -> str:
        """Get logging level."""
        return os.getenv('LOG_LEVEL', 'INFO').upper()
    
    @property
    def ffmpeg_timeout(self) -> int:
        """Get FFmpeg operation timeout in seconds."""
        timeout = os.getenv('FFMPEG_TIMEOUT', '300')
        try:
            return int(timeout)
        except ValueError:
            return 300
    
    @property
    def video_quality(self) -> int:
        """Get video quality setting for FFmpeg (CRF value)."""
        quality = os.getenv('VIDEO_QUALITY', '23')
        try:
            return int(quality)
        except ValueError:
            return 23
    
    @property
    def audio_bitrate(self) -> str:
        """Get default audio bitrate."""
        return os.getenv('AUDIO_BITRATE', '128k')
    
    def _validate_required_vars(self) -> None:
        """Validate that all required environment variables are present."""
        required_vars = ['BOT_TOKEN', 'OWNER_USER_ID']
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        # Validate OWNER_USER_ID is a valid integer
        user_id = os.getenv('OWNER_USER_ID')
        if user_id:
            try:
                int(user_id)
            except ValueError:
                raise ValueError("OWNER_USER_ID must be a valid integer")
    
    def setup_logging(self) -> None:
        """Set up logging configuration."""
        logging.basicConfig(
            level=getattr(logging, self.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('bot.log')
            ]
        )
        
        # Reduce telegram library logging noise
        logging.getLogger('httpx').setLevel(logging.WARNING)
        logging.getLogger('telegram').setLevel(logging.WARNING)

# Global configuration instance
config = Config()