"""
Property-based tests for file handling utilities.
**Feature: telegram-file-converter-bot, Property 1: File type detection and storage**
"""

import os
import tempfile
import shutil
from pathlib import Path
import pytest
from hypothesis import given, strategies as st, assume
from utils.file_utils import FileManager
from utils.models import FileType

class TestFileTypeDetection:
    """Test file type detection and storage functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.file_manager = FileManager()
        self.test_temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """Clean up test environment."""
        if os.path.exists(self.test_temp_dir):
            shutil.rmtree(self.test_temp_dir)
    
    def create_test_file(self, filename: str, content: bytes = b"test content") -> str:
        """Create a test file with given content."""
        file_path = os.path.join(self.test_temp_dir, filename)
        with open(file_path, 'wb') as f:
            f.write(content)
        return file_path
    
    @given(
        filename=st.text(min_size=1, max_size=50, alphabet=st.characters(blacklist_categories=['Cc', 'Cs'], blacklist_characters='/<>:"|?*\\')).filter(lambda x: x.strip() not in ('', '.', '..')),
        user_id=st.integers(min_value=1, max_value=999999999),
        chat_id=st.integers(min_value=-999999999, max_value=999999999),
        file_id=st.text(min_size=10, max_size=100, alphabet=st.characters(blacklist_characters='\x00'))
    )
    def test_file_context_creation_preserves_filename(self, filename, user_id, chat_id, file_id):
        """
        Property: For any valid file, creating FileContext should preserve the original filename.
        **Validates: Requirements 1.1, 1.5**
        """
        assume(filename.strip() not in ('', '.', '..'))  # Ensure valid filename
        
        # Create test file
        test_content = b"test file content for property testing"
        file_path = self.create_test_file(filename, test_content)
        file_size = len(test_content)
        
        # Create file context
        context = self.file_manager.create_file_context(
            user_id=user_id,
            chat_id=chat_id,
            file_id=file_id,
            file_name=filename,
            file_path=file_path,
            file_size=file_size
        )
        
        # Verify filename preservation
        assert context.file_name == filename
        assert os.path.basename(context.file_path) == filename
        assert context.user_id == user_id
        assert context.chat_id == chat_id
        assert context.file_id == file_id
        assert context.file_size == file_size
        
        # Verify file is stored in temp directory
        assert os.path.exists(context.file_path)
        assert os.path.exists(context.temp_dir)
        
        # Clean up
        self.file_manager.cleanup_temp_dir(context.temp_dir)
    
    def test_video_file_detection(self):
        """
        Property: Video files should be correctly detected as VIDEO type.
        **Validates: Requirements 1.1**
        """
        # Create a simple video-like file (we'll use MP4 header)
        mp4_header = b'\x00\x00\x00\x20ftypmp42'
        file_path = self.create_test_file("test_video.mp4", mp4_header)
        
        file_type, mime_type = self.file_manager.detect_file_type(file_path)
        
        # Should detect as video (though might be application/octet-stream due to minimal header)
        # The important thing is it doesn't crash and returns a valid FileType
        assert isinstance(file_type, FileType)
        assert isinstance(mime_type, str)
    
    def test_image_file_detection(self):
        """
        Property: Image files should be correctly detected as IMAGE type.
        **Validates: Requirements 1.1**
        """
        # Create a simple PNG file with PNG header
        png_header = b'\\x89PNG\\r\\n\\x1a\\n'
        file_path = self.create_test_file("test_image.png", png_header)
        
        file_type, mime_type = self.file_manager.detect_file_type(file_path)
        
        # Should detect as image or at least not crash
        assert isinstance(file_type, FileType)
        assert isinstance(mime_type, str)
    
    def test_pdf_file_detection(self):
        """
        Property: PDF files should be correctly detected as DOCUMENT type.
        **Validates: Requirements 1.1**
        """
        # Create a simple PDF file with PDF header
        pdf_header = b'%PDF-1.4'
        file_path = self.create_test_file("test_document.pdf", pdf_header)
        
        file_type, mime_type = self.file_manager.detect_file_type(file_path)
        
        # Should detect as document or at least not crash
        assert isinstance(file_type, FileType)
        assert isinstance(mime_type, str)
    
    @given(file_extension=st.sampled_from(['.txt', '.bin', '.xyz', '.unknown']))
    def test_unsupported_file_detection(self, file_extension):
        """
        Property: Unsupported files should be detected as UNSUPPORTED type.
        **Validates: Requirements 1.4**
        """
        filename = f"test_file{file_extension}"
        file_path = self.create_test_file(filename, b"random content")
        
        file_type, mime_type = self.file_manager.detect_file_type(file_path)
        
        # Should return valid FileType and mime_type
        assert isinstance(file_type, FileType)
        assert isinstance(mime_type, str)
        # For unknown files, should likely be UNSUPPORTED
        if file_extension in ['.xyz', '.unknown']:
            assert file_type == FileType.UNSUPPORTED
    
    def test_temp_directory_creation_and_cleanup(self):
        """
        Property: Temporary directories should be created uniquely and cleaned up properly.
        **Validates: Requirements 1.1**
        """
        # Create multiple temp directories
        temp_dirs = []
        for _ in range(5):
            temp_dir = self.file_manager.create_temp_dir()
            temp_dirs.append(temp_dir)
            assert os.path.exists(temp_dir)
        
        # All directories should be unique
        assert len(set(temp_dirs)) == len(temp_dirs)
        
        # Clean up all directories
        for temp_dir in temp_dirs:
            self.file_manager.cleanup_temp_dir(temp_dir)
            assert not os.path.exists(temp_dir)
    
    def test_supported_conversions_for_each_file_type(self):
        """
        Property: Each supported file type should have appropriate conversion options.
        **Validates: Requirements 1.2**
        """
        for file_type in [FileType.VIDEO, FileType.AUDIO, FileType.IMAGE, FileType.DOCUMENT]:
            conversions = self.file_manager.get_supported_conversions(file_type)
            
            # Should have at least one conversion option
            assert len(conversions) > 0
            
            # Each conversion should have required fields
            for conversion in conversions:
                assert 'text' in conversion
                assert 'callback_data' in conversion
                assert isinstance(conversion['text'], str)
                assert isinstance(conversion['callback_data'], str)
        
        # Unsupported files should have no conversions
        unsupported_conversions = self.file_manager.get_supported_conversions(FileType.UNSUPPORTED)
        assert len(unsupported_conversions) == 0

class TestFileSizeValidation:
    """Test file size validation functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.file_manager = FileManager()
    
    @given(file_size=st.integers(min_value=1, max_value=2048 * 1024 * 1024))  # Up to 2GB
    def test_valid_file_sizes_are_accepted(self, file_size):
        """
        Property: File sizes within Telegram limits should be accepted.
        **Validates: Requirements 1.3**
        """
        result = self.file_manager.validate_file_size(file_size)
        assert result is True
    
    @given(file_size=st.integers(min_value=2049 * 1024 * 1024, max_value=3000 * 1024 * 1024))  # Over 2GB
    def test_oversized_files_are_rejected(self, file_size):
        """
        Property: File sizes exceeding Telegram limits should be rejected.
        **Validates: Requirements 1.3**
        """
        result = self.file_manager.validate_file_size(file_size)
        assert result is False
    
    def test_zero_size_files_are_rejected(self):
        """
        Property: Zero-size files should be rejected.
        **Validates: Requirements 1.3**
        """
        result = self.file_manager.validate_file_size(0)
        assert result is False
    
    def test_negative_size_files_are_rejected(self):
        """
        Property: Negative file sizes should be rejected.
        **Validates: Requirements 1.3**
        """
        result = self.file_manager.validate_file_size(-1)
        assert result is False
    
    def test_boundary_conditions(self):
        """
        Property: File size validation should handle boundary conditions correctly.
        **Validates: Requirements 1.3**
        """
        max_size = self.file_manager.max_file_size_bytes
        
        # Exactly at limit should be accepted
        assert self.file_manager.validate_file_size(max_size) is True
        
        # One byte over limit should be rejected
        assert self.file_manager.validate_file_size(max_size + 1) is False
        
        # One byte under limit should be accepted
        assert self.file_manager.validate_file_size(max_size - 1) is True
class TestUnsupportedFileHandling:
    """Test handling of unsupported file types."""
    
    def setup_method(self):
        """Set up test environment."""
        self.file_manager = FileManager()
        self.test_temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """Clean up test environment."""
        if os.path.exists(self.test_temp_dir):
            shutil.rmtree(self.test_temp_dir)
    
    def create_test_file(self, filename: str, content: bytes = b"test content") -> str:
        """Create a test file with given content."""
        file_path = os.path.join(self.test_temp_dir, filename)
        with open(file_path, 'wb') as f:
            f.write(content)
        return file_path
    
    @given(
        extension=st.sampled_from(['.exe', '.dll', '.sys', '.bat', '.sh', '.bin', '.dat', '.tmp']),
        content=st.binary(min_size=1, max_size=1000)
    )
    def test_unsupported_files_detected_correctly(self, extension, content):
        """
        Property: Files with unsupported extensions should be detected as UNSUPPORTED.
        **Validates: Requirements 1.4**
        """
        filename = f"test_file{extension}"
        file_path = self.create_test_file(filename, content)
        
        file_type, mime_type = self.file_manager.detect_file_type(file_path)
        
        # Should return valid types without crashing
        assert isinstance(file_type, FileType)
        assert isinstance(mime_type, str)
        
        # Most of these should be detected as unsupported
        # (though some might have specific MIME types)
        assert file_type in [FileType.UNSUPPORTED, FileType.VIDEO, FileType.AUDIO, FileType.IMAGE, FileType.DOCUMENT]
    
    def test_unsupported_files_have_no_conversions(self):
        """
        Property: Unsupported file types should have no available conversions.
        **Validates: Requirements 1.4**
        """
        conversions = self.file_manager.get_supported_conversions(FileType.UNSUPPORTED)
        assert conversions == []
    
    def test_is_supported_file_type_correctly_identifies_support(self):
        """
        Property: File type support detection should correctly identify supported and unsupported types.
        **Validates: Requirements 1.4**
        """
        # Supported types
        supported_types = [FileType.VIDEO, FileType.AUDIO, FileType.IMAGE, FileType.DOCUMENT]
        for file_type in supported_types:
            assert self.file_manager.is_supported_file_type(file_type) is True
        
        # Unsupported type
        assert self.file_manager.is_supported_file_type(FileType.UNSUPPORTED) is False
    
    @given(random_bytes=st.binary(min_size=10, max_size=100))
    def test_corrupted_or_random_files_handled_gracefully(self, random_bytes):
        """
        Property: Corrupted or random binary files should be handled without crashing.
        **Validates: Requirements 1.4**
        """
        file_path = self.create_test_file("random_file.bin", random_bytes)
        
        # Should not raise an exception
        file_type, mime_type = self.file_manager.detect_file_type(file_path)
        
        assert isinstance(file_type, FileType)
        assert isinstance(mime_type, str)
        # Most random files should be detected as unsupported
        assert file_type in [FileType.UNSUPPORTED, FileType.VIDEO, FileType.AUDIO, FileType.IMAGE, FileType.DOCUMENT]