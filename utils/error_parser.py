"""
Error parsing utilities for user-friendly error messages.
"""

import re
import logging

logger = logging.getLogger(__name__)

class ErrorParser:
    """Parses technical errors into user-friendly messages."""
    
    @staticmethod
    def parse_ffmpeg_error(error_message: str) -> str:
        """
        Parse FFmpeg error message into user-friendly format.
        
        Args:
            error_message: Raw FFmpeg error message
            
        Returns:
            User-friendly error message
        """
        error_lower = error_message.lower()
        
        # Common FFmpeg error patterns
        if 'no such file or directory' in error_lower:
            return "File not found or inaccessible"
        elif 'permission denied' in error_lower:
            return "Permission denied - cannot access file"
        elif 'invalid data found' in error_lower:
            return "Invalid or corrupted file format"
        elif 'codec not found' in error_lower:
            return "Unsupported codec or format"
        elif 'no space left' in error_lower:
            return "Insufficient disk space"
        elif 'timeout' in error_lower:
            return "Operation timed out - file may be too large"
        elif 'memory' in error_lower:
            return "Insufficient memory to process file"
        elif 'unsupported' in error_lower:
            return "Unsupported file format or codec"
        else:
            # Generic fallback
            return "File processing failed - please try a different file"
    
    @staticmethod
    def parse_pillow_error(error_message: str) -> str:
        """
        Parse Pillow error message into user-friendly format.
        
        Args:
            error_message: Raw Pillow error message
            
        Returns:
            User-friendly error message
        """
        error_lower = error_message.lower()
        
        if 'cannot identify image file' in error_lower:
            return "Invalid or corrupted image file"
        elif 'unsupported format' in error_lower:
            return "Unsupported image format"
        elif 'truncated' in error_lower:
            return "Incomplete or corrupted image file"
        elif 'permission denied' in error_lower:
            return "Cannot access image file"
        elif 'no space left' in error_lower:
            return "Insufficient disk space"
        else:
            return "Image processing failed - please try a different image"
    
    @staticmethod
    def parse_pdf_error(error_message: str) -> str:
        """
        Parse PDF processing error message into user-friendly format.
        
        Args:
            error_message: Raw PDF error message
            
        Returns:
            User-friendly error message
        """
        error_lower = error_message.lower()
        
        if 'password' in error_lower or 'encrypted' in error_lower:
            return "PDF is password protected"
        elif 'corrupted' in error_lower or 'damaged' in error_lower:
            return "PDF file is corrupted or damaged"
        elif 'unsupported' in error_lower:
            return "Unsupported PDF format"
        elif 'permission denied' in error_lower:
            return "Cannot access PDF file"
        elif 'no space left' in error_lower:
            return "Insufficient disk space"
        else:
            return "PDF processing failed - please try a different PDF"
    
    @staticmethod
    def get_user_friendly_error(error_message: str, operation_type: str = "general") -> str:
        """
        Get user-friendly error message based on operation type.
        
        Args:
            error_message: Raw error message
            operation_type: Type of operation (ffmpeg, pillow, pdf, general)
            
        Returns:
            User-friendly error message
        """
        try:
            if operation_type == "ffmpeg":
                return ErrorParser.parse_ffmpeg_error(error_message)
            elif operation_type == "pillow":
                return ErrorParser.parse_pillow_error(error_message)
            elif operation_type == "pdf":
                return ErrorParser.parse_pdf_error(error_message)
            else:
                # Generic error parsing
                error_lower = error_message.lower()
                if 'permission denied' in error_lower:
                    return "Permission denied - cannot access file"
                elif 'no such file' in error_lower:
                    return "File not found"
                elif 'no space left' in error_lower:
                    return "Insufficient disk space"
                elif 'timeout' in error_lower:
                    return "Operation timed out"
                else:
                    return "Processing failed - please try again"
                    
        except Exception as e:
            logger.warning(f"Error parsing failed: {e}")
            return "An unexpected error occurred"

# Global error parser instance
error_parser = ErrorParser()