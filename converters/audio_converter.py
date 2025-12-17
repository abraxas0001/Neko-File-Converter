"""
Audio converter for the Telegram File Converter Bot.
Handles audio conversion using FFmpeg.
"""

import os
import asyncio
import subprocess
import logging
import shutil
from typing import Dict, Any, Callable, Optional
from utils.models import ConversionStatus

logger = logging.getLogger(__name__)

class AudioConverter:
    """Handles audio conversion operations using FFmpeg."""
    
    def __init__(self):
        """Initialize audio converter."""
        self.ffmpeg_path = self._find_ffmpeg()
    
    def _find_ffmpeg(self) -> Optional[str]:
        """Find FFmpeg executable."""
        # Check if ffmpeg is in PATH
        ffmpeg_path = shutil.which('ffmpeg')
        if ffmpeg_path:
            logger.info(f"Found FFmpeg at: {ffmpeg_path}")
            return ffmpeg_path
        
        # Check common installation paths on Windows
        common_paths = [
            r"C:\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
            os.path.join(os.getcwd(), "ffmpeg", "bin", "ffmpeg.exe"),
            os.path.join(os.getcwd(), "ffmpeg.exe")
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                logger.info(f"Found FFmpeg at: {path}")
                return path
        
        logger.warning("FFmpeg not found. Audio conversion will not be available.")
        return None
    
    def is_available(self) -> bool:
        """Check if FFmpeg is available."""
        return self.ffmpeg_path is not None
    
    async def convert_to_mp3(
        self,
        input_path: str,
        output_path: str,
        bitrate: str = "192k",
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Convert audio to MP3 format.
        
        Args:
            input_path: Path to input audio file
            output_path: Path for output MP3 file
            bitrate: Audio bitrate (default: 192k)
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if conversion successful, False otherwise
        """
        if not self.is_available():
            raise RuntimeError("FFmpeg is not available. Please install FFmpeg to use audio conversion.")
        
        try:
            if progress_callback:
                await progress_callback(0, "Starting MP3 conversion...")
            
            # FFmpeg command for MP3 conversion
            cmd = [
                self.ffmpeg_path,
                '-i', input_path,
                '-c:a', 'mp3',      # MP3 codec
                '-b:a', bitrate,    # Audio bitrate
                '-map_metadata', '0',  # Preserve metadata
                '-y',               # Overwrite output file
                output_path
            ]
            
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            
            # Run FFmpeg with progress monitoring
            success = await self._run_ffmpeg_with_progress(
                cmd, input_path, progress_callback, "Converting to MP3"
            )
            
            if success and progress_callback:
                await progress_callback(100, "MP3 conversion completed!")
            
            return success
            
        except Exception as e:
            logger.error(f"MP3 conversion failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Conversion failed: {str(e)}")
            return False
    
    async def convert_to_aac(
        self,
        input_path: str,
        output_path: str,
        bitrate: str = "128k",
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Convert audio to AAC format.
        
        Args:
            input_path: Path to input audio file
            output_path: Path for output AAC file
            bitrate: Audio bitrate (default: 128k)
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if conversion successful, False otherwise
        """
        if not self.is_available():
            raise RuntimeError("FFmpeg is not available. Please install FFmpeg to use audio conversion.")
        
        try:
            if progress_callback:
                await progress_callback(0, "Starting AAC conversion...")
            
            # FFmpeg command for AAC conversion
            cmd = [
                self.ffmpeg_path,
                '-i', input_path,
                '-c:a', 'aac',      # AAC codec
                '-b:a', bitrate,    # Audio bitrate
                '-map_metadata', '0',  # Preserve metadata
                '-y',               # Overwrite output file
                output_path
            ]
            
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            
            success = await self._run_ffmpeg_with_progress(
                cmd, input_path, progress_callback, "Converting to AAC"
            )
            
            if success and progress_callback:
                await progress_callback(100, "AAC conversion completed!")
            
            return success
            
        except Exception as e:
            logger.error(f"AAC conversion failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Conversion failed: {str(e)}")
            return False
    
    async def change_bitrate(
        self,
        input_path: str,
        output_path: str,
        bitrate: str,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Change audio bitrate while preserving format.
        
        Args:
            input_path: Path to input audio file
            output_path: Path for output file
            bitrate: Target bitrate (e.g., "128k", "256k")
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if conversion successful, False otherwise
        """
        if not self.is_available():
            raise RuntimeError("FFmpeg is not available. Please install FFmpeg to use bitrate conversion.")
        
        try:
            if progress_callback:
                await progress_callback(0, f"Changing bitrate to {bitrate}...")
            
            # Detect input format and use same codec
            input_ext = os.path.splitext(input_path)[1].lower()
            
            if input_ext in ['.mp3']:
                codec = 'mp3'
            elif input_ext in ['.aac', '.m4a']:
                codec = 'aac'
            elif input_ext in ['.ogg']:
                codec = 'libvorbis'
            else:
                # Default to mp3 for unknown formats
                codec = 'mp3'
            
            cmd = [
                self.ffmpeg_path,
                '-i', input_path,
                '-c:a', codec,
                '-b:a', bitrate,
                '-map_metadata', '0',  # Preserve metadata
                '-y',
                output_path
            ]
            
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            
            success = await self._run_ffmpeg_with_progress(
                cmd, input_path, progress_callback, f"Changing bitrate to {bitrate}"
            )
            
            if success and progress_callback:
                await progress_callback(100, f"Bitrate changed to {bitrate}!")
            
            return success
            
        except Exception as e:
            logger.error(f"Bitrate change failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Bitrate change failed: {str(e)}")
            return False
    
    async def _run_ffmpeg_with_progress(
        self,
        cmd: list,
        input_path: str,
        progress_callback: Optional[Callable],
        operation: str
    ) -> bool:
        """
        Run FFmpeg command with progress monitoring.
        
        Args:
            cmd: FFmpeg command as list
            input_path: Input file path for duration calculation
            progress_callback: Progress callback function
            operation: Description of operation for progress messages
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Get audio duration for progress calculation
            duration = await self._get_audio_duration(input_path)
            
            # Start FFmpeg process
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            # Monitor progress
            if progress_callback and duration:
                await self._monitor_ffmpeg_progress(
                    process, duration, progress_callback, operation
                )
            
            # Wait for completion
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                logger.info(f"FFmpeg completed successfully")
                return True
            else:
                error_msg = stderr.decode('utf-8', errors='ignore')
                logger.error(f"FFmpeg failed with return code {process.returncode}: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"FFmpeg execution failed: {e}")
            return False
    
    async def _get_audio_duration(self, input_path: str) -> Optional[float]:
        """Get audio duration in seconds."""
        try:
            cmd = [
                self.ffmpeg_path,
                '-i', input_path,
                '-f', 'null',
                '-'
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            # Parse duration from stderr
            stderr_text = stderr.decode('utf-8', errors='ignore')
            for line in stderr_text.split('\n'):
                if 'Duration:' in line:
                    duration_str = line.split('Duration:')[1].split(',')[0].strip()
                    # Parse HH:MM:SS.ss format
                    time_parts = duration_str.split(':')
                    if len(time_parts) == 3:
                        hours = float(time_parts[0])
                        minutes = float(time_parts[1])
                        seconds = float(time_parts[2])
                        return hours * 3600 + minutes * 60 + seconds
            
            return None
            
        except Exception as e:
            logger.warning(f"Could not get audio duration: {e}")
            return None
    
    async def _monitor_ffmpeg_progress(
        self,
        process: asyncio.subprocess.Process,
        duration: float,
        progress_callback: Callable,
        operation: str
    ) -> None:
        """Monitor FFmpeg progress and call progress callback."""
        try:
            while process.returncode is None:
                await asyncio.sleep(1)
                
                # This is a simplified progress monitoring
                # In a real implementation, you'd parse FFmpeg's progress output
                # For now, we'll simulate progress
                if progress_callback:
                    # Simulate progress based on time elapsed
                    import time
                    elapsed = time.time() - getattr(self, '_start_time', time.time())
                    if not hasattr(self, '_start_time'):
                        self._start_time = time.time()
                    
                    # Estimate progress (very rough)
                    estimated_progress = min(90, (elapsed / (duration * 0.05)) * 100)
                    await progress_callback(estimated_progress, f"{operation}... {estimated_progress:.0f}%")
                
        except Exception as e:
            logger.warning(f"Progress monitoring failed: {e}")

# Global audio converter instance
audio_converter = AudioConverter()