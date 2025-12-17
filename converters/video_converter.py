"""
Video converter for the Telegram File Converter Bot.
Handles video conversion using FFmpeg.
"""

import os
import asyncio
import subprocess
import logging
import shutil
from typing import Dict, Any, Callable, Optional
from utils.models import ConversionStatus

logger = logging.getLogger(__name__)

class VideoConverter:
    """Handles video conversion operations using FFmpeg."""
    
    def __init__(self):
        """Initialize video converter."""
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
        
        logger.warning("FFmpeg not found. Video conversion will not be available.")
        return None
    
    def is_available(self) -> bool:
        """Check if FFmpeg is available."""
        return self.ffmpeg_path is not None
    
    async def convert_to_mp4(
        self,
        input_path: str,
        output_path: str,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Convert video to MP4 format with H.264 and AAC.
        
        Args:
            input_path: Path to input video file
            output_path: Path for output MP4 file
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if conversion successful, False otherwise
        """
        if not self.is_available():
            raise RuntimeError("FFmpeg is not available. Please install FFmpeg to use video conversion.")
        
        try:
            if progress_callback:
                await progress_callback(0, "Starting MP4 conversion...")
            
            # FFmpeg command for MP4 conversion with H.264 and AAC
            cmd = [
                self.ffmpeg_path,
                '-i', input_path,
                '-c:v', 'libx264',  # H.264 video codec
                '-c:a', 'aac',      # AAC audio codec
                '-preset', 'medium', # Balance between speed and compression
                '-crf', '23',       # Good quality/size balance
                '-movflags', '+faststart',  # Optimize for streaming
                '-y',               # Overwrite output file
                output_path
            ]
            
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            
            # Run FFmpeg with progress monitoring
            success = await self._run_ffmpeg_with_progress(
                cmd, input_path, progress_callback, "Converting to MP4"
            )
            
            if success and progress_callback:
                await progress_callback(100, "MP4 conversion completed!")
            
            return success
            
        except Exception as e:
            logger.error(f"MP4 conversion failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Conversion failed: {str(e)}")
            return False
    
    async def extract_audio(
        self,
        input_path: str,
        output_path: str,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Extract audio from video and convert to MP3.
        
        Args:
            input_path: Path to input video file
            output_path: Path for output MP3 file
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if extraction successful, False otherwise
        """
        if not self.is_available():
            raise RuntimeError("FFmpeg is not available. Please install FFmpeg to use audio extraction.")
        
        try:
            if progress_callback:
                await progress_callback(0, "Starting audio extraction...")
            
            # FFmpeg command for audio extraction
            cmd = [
                self.ffmpeg_path,
                '-i', input_path,
                '-vn',              # No video
                '-c:a', 'mp3',      # MP3 audio codec
                '-b:a', '192k',     # Audio bitrate
                '-y',               # Overwrite output file
                output_path
            ]
            
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            
            success = await self._run_ffmpeg_with_progress(
                cmd, input_path, progress_callback, "Extracting audio"
            )
            
            if success and progress_callback:
                await progress_callback(100, "Audio extraction completed!")
            
            return success
            
        except Exception as e:
            logger.error(f"Audio extraction failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Extraction failed: {str(e)}")
            return False
    
    async def compress_video(
        self,
        input_path: str,
        output_path: str,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Compress video to reduce file size.
        
        Args:
            input_path: Path to input video file
            output_path: Path for output compressed file
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if compression successful, False otherwise
        """
        if not self.is_available():
            raise RuntimeError("FFmpeg is not available. Please install FFmpeg to use video compression.")
        
        try:
            if progress_callback:
                await progress_callback(0, "Starting video compression...")
            
            # FFmpeg command for compression
            cmd = [
                self.ffmpeg_path,
                '-i', input_path,
                '-c:v', 'libx264',
                '-crf', '28',       # Higher CRF = more compression
                '-preset', 'slow',  # Better compression
                '-c:a', 'aac',
                '-b:a', '128k',     # Lower audio bitrate
                '-y',
                output_path
            ]
            
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            
            success = await self._run_ffmpeg_with_progress(
                cmd, input_path, progress_callback, "Compressing video"
            )
            
            if success and progress_callback:
                await progress_callback(100, "Video compression completed!")
            
            return success
            
        except Exception as e:
            logger.error(f"Video compression failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Compression failed: {str(e)}")
            return False
    
    async def change_resolution(
        self,
        input_path: str,
        output_path: str,
        resolution: str,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Change video resolution.
        
        Args:
            input_path: Path to input video file
            output_path: Path for output file
            resolution: Target resolution ('480p' or '720p')
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if conversion successful, False otherwise
        """
        if not self.is_available():
            raise RuntimeError("FFmpeg is not available. Please install FFmpeg to use resolution change.")
        
        try:
            if progress_callback:
                await progress_callback(0, f"Starting resolution change to {resolution}...")
            
            # Map resolution to FFmpeg scale filter
            resolution_map = {
                '480p': 'scale=-2:480',
                '720p': 'scale=-2:720'
            }
            
            if resolution not in resolution_map:
                raise ValueError(f"Unsupported resolution: {resolution}")
            
            scale_filter = resolution_map[resolution]
            
            cmd = [
                self.ffmpeg_path,
                '-i', input_path,
                '-vf', scale_filter,
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-y',
                output_path
            ]
            
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            
            success = await self._run_ffmpeg_with_progress(
                cmd, input_path, progress_callback, f"Changing resolution to {resolution}"
            )
            
            if success and progress_callback:
                await progress_callback(100, f"Resolution changed to {resolution}!")
            
            return success
            
        except Exception as e:
            logger.error(f"Resolution change failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Resolution change failed: {str(e)}")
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
            # Get video duration for progress calculation
            duration = await self._get_video_duration(input_path)
            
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
    
    async def _get_video_duration(self, input_path: str) -> Optional[float]:
        """Get video duration in seconds."""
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
            logger.warning(f"Could not get video duration: {e}")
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
                    estimated_progress = min(90, (elapsed / (duration * 0.1)) * 100)
                    await progress_callback(estimated_progress, f"{operation}... {estimated_progress:.0f}%")
                
        except Exception as e:
            logger.warning(f"Progress monitoring failed: {e}")

# Global video converter instance
video_converter = VideoConverter()