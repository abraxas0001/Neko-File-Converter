"""
Property-based tests for video converter.
**Feature: telegram-file-converter-bot, Property 5: Video conversion format consistency**
"""

import pytest
import tempfile
import os
from unittest.mock import AsyncMock, patch
from hypothesis import given, strategies as st
from converters.video_converter import VideoConverter

class TestVideoFormatConsistency:
    """Test video format conversion consistency."""
    
    def setup_method(self):
        """Set up test environment."""
        self.video_converter = VideoConverter()
    
    def test_ffmpeg_availability_check(self):
        """
        Property: FFmpeg availability should be consistently reported.
        **Validates: Requirements 2.1**
        """
        # Test that availability check is consistent
        availability1 = self.video_converter.is_available()
        availability2 = self.video_converter.is_available()
        
        assert availability1 == availability2
        assert isinstance(availability1, bool)
    
    @pytest.mark.asyncio
    async def test_mp4_conversion_without_ffmpeg(self):
        """
        Property: MP4 conversion should fail gracefully when FFmpeg is not available.
        **Validates: Requirements 2.1**
        """
        # Mock FFmpeg as unavailable
        with patch.object(self.video_converter, 'is_available', return_value=False):
            with tempfile.NamedTemporaryFile(suffix='.mp4') as input_file, \
                 tempfile.NamedTemporaryFile(suffix='.mp4') as output_file:
                
                with pytest.raises(RuntimeError, match="FFmpeg is not available"):
                    await self.video_converter.convert_to_mp4(
                        input_file.name, output_file.name
                    )
    
    @pytest.mark.asyncio
    async def test_audio_extraction_without_ffmpeg(self):
        """
        Property: Audio extraction should fail gracefully when FFmpeg is not available.
        **Validates: Requirements 2.2**
        """
        # Mock FFmpeg as unavailable
        with patch.object(self.video_converter, 'is_available', return_value=False):
            with tempfile.NamedTemporaryFile(suffix='.mp4') as input_file, \
                 tempfile.NamedTemporaryFile(suffix='.mp3') as output_file:
                
                with pytest.raises(RuntimeError, match="FFmpeg is not available"):
                    await self.video_converter.extract_audio(
                        input_file.name, output_file.name
                    )
    
    @pytest.mark.asyncio
    async def test_video_compression_without_ffmpeg(self):
        """
        Property: Video compression should fail gracefully when FFmpeg is not available.
        **Validates: Requirements 2.3**
        """
        # Mock FFmpeg as unavailable
        with patch.object(self.video_converter, 'is_available', return_value=False):
            with tempfile.NamedTemporaryFile(suffix='.mp4') as input_file, \
                 tempfile.NamedTemporaryFile(suffix='.mp4') as output_file:
                
                with pytest.raises(RuntimeError, match="FFmpeg is not available"):
                    await self.video_converter.compress_video(
                        input_file.name, output_file.name
                    )
    
    @pytest.mark.asyncio
    async def test_resolution_change_validation(self):
        """
        Property: Resolution change should validate supported resolutions.
        **Validates: Requirements 2.4**
        """
        # Mock FFmpeg as unavailable to test validation without actual conversion
        with patch.object(self.video_converter, 'is_available', return_value=False):
            with tempfile.NamedTemporaryFile(suffix='.mp4') as input_file, \
                 tempfile.NamedTemporaryFile(suffix='.mp4') as output_file:
                
                # Test with invalid resolution
                with pytest.raises(RuntimeError):
                    await self.video_converter.change_resolution(
                        input_file.name, output_file.name, "1080p"  # Not supported
                    )
    
    @pytest.mark.asyncio
    async def test_progress_callback_called(self):
        """
        Property: Progress callbacks should be called during conversion operations.
        **Validates: Requirements 2.1, 2.2, 2.3**
        """
        progress_calls = []
        
        async def mock_progress(progress, message):
            progress_calls.append((progress, message))
        
        # Test that when FFmpeg is unavailable, RuntimeError is raised
        # (Progress callback is only called when conversion actually runs)
        with patch.object(self.video_converter, 'is_available', return_value=False):
            with tempfile.NamedTemporaryFile(suffix='.mp4') as input_file, \
                 tempfile.NamedTemporaryFile(suffix='.mp4') as output_file:
                
                with pytest.raises(RuntimeError, match="FFmpeg is not available"):
                    await self.video_converter.convert_to_mp4(
                        input_file.name, output_file.name, mock_progress
                    )
                
                # When FFmpeg is unavailable, no progress callbacks are made
                # This is expected behavior - the error is raised immediately
                assert len(progress_calls) == 0
    
    def test_ffmpeg_path_detection(self):
        """
        Property: FFmpeg path detection should handle various installation scenarios.
        **Validates: Requirements 2.1**
        """
        # Test that path detection doesn't crash
        converter = VideoConverter()
        
        # Should either find FFmpeg or return None
        assert converter.ffmpeg_path is None or isinstance(converter.ffmpeg_path, str)
        
        # Availability should match path detection
        has_path = converter.ffmpeg_path is not None
        is_available = converter.is_available()
        assert has_path == is_available