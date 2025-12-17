"""
File utilities for the Telegram File Converter Bot.
Handles file operations, type detection, and temporary file management.
"""

import os
import shutil
import tempfile
import mimetypes
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
from utils.models import FileType, FileContext
from utils.config import config

class FileManager:
    """Manages file operations and temporary storage."""
    
    def __init__(self):
        """Initialize file manager with temp directory."""
        self.temp_base_dir = Path(config.temp_dir)
        self.temp_base_dir.mkdir(exist_ok=True)
        self.max_file_size_bytes = config.max_file_size_mb * 1024 * 1024
    
    def create_temp_dir(self) -> str:
        """Create a unique temporary directory for a conversion job."""
        job_id = str(uuid.uuid4())
        temp_dir = self.temp_base_dir / job_id
        temp_dir.mkdir(exist_ok=True)
        return str(temp_dir)
    
    def cleanup_temp_dir(self, temp_dir: str) -> None:
        """Remove temporary directory and all its contents."""
        try:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
        except Exception as e:
            # Log error but don't raise - cleanup should be non-blocking
            import logging
            logging.error(f"Failed to cleanup temp directory {temp_dir}: {e}")
    
    def detect_file_type(self, file_path: str) -> Tuple[FileType, str]:
        """
        Detect file type using MIME type analysis and file extensions.
        
        Args:
            file_path: Path to the file to analyze
            
        Returns:
            Tuple of (FileType, mime_type)
        """
        try:
            # Use mimetypes for cross-platform compatibility
            mime_type, _ = mimetypes.guess_type(file_path)
            
            if not mime_type:
                # Fallback to extension-based detection
                file_ext = os.path.splitext(file_path)[1].lower()
                mime_type = self._get_mime_from_extension(file_ext)
            
            # Categorize based on MIME type
            if mime_type.startswith('video/'):
                return FileType.VIDEO, mime_type
            elif mime_type.startswith('audio/'):
                return FileType.AUDIO, mime_type
            elif mime_type.startswith('image/'):
                return FileType.IMAGE, mime_type
            elif mime_type == 'application/pdf':
                return FileType.DOCUMENT, mime_type
            else:
                return FileType.UNSUPPORTED, mime_type
                
        except Exception:
            return FileType.UNSUPPORTED, 'application/octet-stream'
    
    def _get_mime_from_extension(self, ext: str) -> str:
        """
        Get MIME type from file extension as fallback.
        
        Args:
            ext: File extension (including dot)
            
        Returns:
            MIME type string
        """
        extension_map = {
            # Video formats
            '.mp4': 'video/mp4',
            '.avi': 'video/x-msvideo',
            '.mov': 'video/quicktime',
            '.mkv': 'video/x-matroska',
            '.webm': 'video/webm',
            '.flv': 'video/x-flv',
            '.wmv': 'video/x-ms-wmv',
            
            # Audio formats
            '.mp3': 'audio/mpeg',
            '.aac': 'audio/aac',
            '.wav': 'audio/wav',
            '.flac': 'audio/flac',
            '.ogg': 'audio/ogg',
            '.m4a': 'audio/mp4',
            '.wma': 'audio/x-ms-wma',
            
            # Image formats
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.webp': 'image/webp',
            '.bmp': 'image/bmp',
            '.tiff': 'image/tiff',
            '.svg': 'image/svg+xml',
            
            # Document formats
            '.pdf': 'application/pdf',
        }
        
        return extension_map.get(ext, 'application/octet-stream')
    
    def validate_file_size(self, file_size: int) -> bool:
        """
        Validate that file size is within Telegram limits.
        
        Args:
            file_size: Size of file in bytes
            
        Returns:
            True if file size is acceptable, False otherwise
        """
        return file_size > 0 and file_size <= self.max_file_size_bytes
    
    def create_file_context(
        self,
        user_id: int,
        chat_id: int,
        file_id: str,
        file_name: str,
        file_path: str,
        file_size: int
    ) -> FileContext:
        """
        Create a FileContext object with file type detection.
        
        Args:
            user_id: Telegram user ID
            chat_id: Telegram chat ID
            file_id: Telegram file ID
            file_name: Original filename
            file_path: Path to downloaded file
            file_size: File size in bytes
            
        Returns:
            FileContext object with detected file type and metadata
        """
        file_type, mime_type = self.detect_file_type(file_path)
        temp_dir = self.create_temp_dir()
        
        # Move file to temp directory with preserved name
        temp_file_path = os.path.join(temp_dir, file_name)
        shutil.move(file_path, temp_file_path)
        
        return FileContext(
            user_id=user_id,
            chat_id=chat_id,
            file_id=file_id,
            file_name=file_name,
            file_path=temp_file_path,
            file_type=file_type,
            file_size=file_size,
            mime_type=mime_type,
            temp_dir=temp_dir,
            created_at=datetime.now()
        )
    
    def get_supported_conversions(self, file_type: FileType) -> list:
        """
        Get list of supported conversion options for a file type.
        
        Args:
            file_type: The detected file type
            
        Returns:
            List of conversion option dictionaries
        """
        conversions = {
            FileType.VIDEO: [
                {"text": "🎬 Convert to MP4", "callback_data": "convert_mp4"},
                {"text": "🎵 Extract Audio (MP3)", "callback_data": "extract_audio"},
                {"text": "📦 Compress Video", "callback_data": "compress_video"},
                {"text": "📺 Change Resolution", "callback_data": "change_resolution"},
                {"text": "🔧 Change Codec", "callback_data": "change_codec"}
            ],
            FileType.AUDIO: [
                {"text": "🎵 Convert to MP3", "callback_data": "convert_mp3"},
                {"text": "🎶 Convert to AAC", "callback_data": "convert_aac"},
                {"text": "🔊 Change Bitrate", "callback_data": "change_bitrate"}
            ],
            FileType.IMAGE: [
                {"text": "📄 Convert to PDF", "callback_data": "image_to_pdf"},
                {"text": "🖼️ Convert to PNG", "callback_data": "convert_png"},
                {"text": "📸 Convert to JPG", "callback_data": "convert_jpg"},
                {"text": "🌐 Convert to WebP", "callback_data": "convert_webp"}
            ],
            FileType.DOCUMENT: [
                {"text": "🖼️ PDF to Images", "callback_data": "pdf_to_images"},
                {"text": "📄 Merge Images to PDF", "callback_data": "merge_to_pdf"}
            ]
        }
        
        return conversions.get(file_type, [])
    
    def is_supported_file_type(self, file_type: FileType) -> bool:
        """Check if file type is supported for conversion."""
        return file_type in [FileType.VIDEO, FileType.AUDIO, FileType.IMAGE, FileType.DOCUMENT]

# Global file manager instance
file_manager = FileManager()