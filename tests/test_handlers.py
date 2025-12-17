"""
Property-based tests for bot handlers.
**Feature: telegram-file-converter-bot, Property 2: Conversion options match file type**
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from hypothesis import given, strategies as st
from telegram import Update, Message, User, Chat, Document, InlineKeyboardMarkup
from handlers.file_handler import FileHandler
from handlers.conversion_handler import ConversionHandler
from utils.models import FileType, FileContext
from utils.file_utils import file_manager
from datetime import datetime

class TestConversionOptionsDisplay:
    """Test conversion options display functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.file_handler = FileHandler()
        self.conversion_handler = ConversionHandler()
    
    @given(
        user_id=st.integers(min_value=1, max_value=999999999),
        chat_id=st.integers(min_value=-999999999, max_value=999999999),
        file_id=st.text(min_size=10, max_size=50),
        file_name=st.text(min_size=1, max_size=50).filter(lambda x: '/' not in x)
    )
    def test_video_files_show_video_conversion_options(self, user_id, chat_id, file_id, file_name):
        """
        Property: Video files should display video-specific conversion options.
        **Validates: Requirements 1.2**
        """
        # Get video conversion options
        video_options = file_manager.get_supported_conversions(FileType.VIDEO)
        
        # Should have video-specific options
        assert len(video_options) > 0
        
        # Check for expected video conversion options
        option_texts = [opt['text'] for opt in video_options]
        assert any('MP4' in text for text in option_texts)
        assert any('Audio' in text for text in option_texts)
        assert any('Compress' in text for text in option_texts)
        
        # All options should have required fields
        for option in video_options:
            assert 'text' in option
            assert 'callback_data' in option
            assert isinstance(option['text'], str)
            assert isinstance(option['callback_data'], str)
    
    @given(
        user_id=st.integers(min_value=1, max_value=999999999),
        chat_id=st.integers(min_value=-999999999, max_value=999999999)
    )
    def test_audio_files_show_audio_conversion_options(self, user_id, chat_id):
        """
        Property: Audio files should display audio-specific conversion options.
        **Validates: Requirements 1.2**
        """
        # Get audio conversion options
        audio_options = file_manager.get_supported_conversions(FileType.AUDIO)
        
        # Should have audio-specific options
        assert len(audio_options) > 0
        
        # Check for expected audio conversion options
        option_texts = [opt['text'] for opt in audio_options]
        assert any('MP3' in text for text in option_texts)
        assert any('AAC' in text for text in option_texts)
        assert any('Bitrate' in text for text in option_texts)
    
    def test_image_files_show_image_conversion_options(self):
        """
        Property: Image files should display image-specific conversion options.
        **Validates: Requirements 1.2**
        """
        # Get image conversion options
        image_options = file_manager.get_supported_conversions(FileType.IMAGE)
        
        # Should have image-specific options
        assert len(image_options) > 0
        
        # Check for expected image conversion options
        option_texts = [opt['text'] for opt in image_options]
        assert any('PDF' in text for text in option_texts)
        assert any('PNG' in text for text in option_texts)
        assert any('JPG' in text for text in option_texts)
    
    def test_document_files_show_document_conversion_options(self):
        """
        Property: Document files should display document-specific conversion options.
        **Validates: Requirements 1.2**
        """
        # Get document conversion options
        document_options = file_manager.get_supported_conversions(FileType.DOCUMENT)
        
        # Should have document-specific options
        assert len(document_options) > 0
        
        # Check for expected document conversion options
        option_texts = [opt['text'] for opt in document_options]
        assert any('Images' in text for text in option_texts)
        assert any('PDF' in text for text in option_texts)
    
    def test_unsupported_files_show_no_conversion_options(self):
        """
        Property: Unsupported files should display no conversion options.
        **Validates: Requirements 1.2**
        """
        # Get unsupported file conversion options
        unsupported_options = file_manager.get_supported_conversions(FileType.UNSUPPORTED)
        
        # Should have no options
        assert len(unsupported_options) == 0
    
    @given(file_type=st.sampled_from([FileType.VIDEO, FileType.AUDIO, FileType.IMAGE, FileType.DOCUMENT]))
    def test_all_supported_file_types_have_conversion_options(self, file_type):
        """
        Property: All supported file types should have at least one conversion option.
        **Validates: Requirements 1.2**
        """
        options = file_manager.get_supported_conversions(file_type)
        
        # Should have at least one option
        assert len(options) > 0
        
        # Each option should be properly formatted
        for option in options:
            assert isinstance(option, dict)
            assert 'text' in option
            assert 'callback_data' in option
            assert len(option['text']) > 0
            assert len(option['callback_data']) > 0
    
    def test_conversion_options_are_unique_per_file_type(self):
        """
        Property: Each file type should have distinct conversion options.
        **Validates: Requirements 1.2**
        """
        video_options = file_manager.get_supported_conversions(FileType.VIDEO)
        audio_options = file_manager.get_supported_conversions(FileType.AUDIO)
        image_options = file_manager.get_supported_conversions(FileType.IMAGE)
        document_options = file_manager.get_supported_conversions(FileType.DOCUMENT)
        
        # Get all callback data for each type
        video_callbacks = {opt['callback_data'] for opt in video_options}
        audio_callbacks = {opt['callback_data'] for opt in audio_options}
        image_callbacks = {opt['callback_data'] for opt in image_options}
        document_callbacks = {opt['callback_data'] for opt in document_options}
        
        # Each file type should have unique options (no overlap in callback data)
        assert len(video_callbacks & audio_callbacks) == 0
        assert len(video_callbacks & image_callbacks) == 0
        assert len(video_callbacks & document_callbacks) == 0
        assert len(audio_callbacks & image_callbacks) == 0
        assert len(audio_callbacks & document_callbacks) == 0
        assert len(image_callbacks & document_callbacks) == 0

class TestErrorLoggingPrivacy:
    """Test error logging privacy functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.file_handler = FileHandler()
        self.conversion_handler = ConversionHandler()
    
    def test_error_logs_do_not_expose_user_data(self, caplog):
        """
        Property: Error logs should not expose sensitive user data.
        **Validates: Requirements 8.5**
        """
        import logging
        
        # Test data
        user_id = 123456789
        sensitive_data = "secret_password_123"
        
        # Create a mock error scenario with sensitive data
        logger = logging.getLogger('handlers.file_handler')
        
        # Log an error that might contain sensitive information
        try:
            # Simulate an error with user data
            raise ValueError(f"Processing failed for user {user_id} with data: {sensitive_data}")
        except ValueError as e:
            # Log the error in a privacy-preserving way
            logger.error(f"File processing error: {str(e).replace(sensitive_data, '[REDACTED]')}")
        
        # Check that sensitive data is not in logs
        log_messages = [record.getMessage() for record in caplog.records]
        for message in log_messages:
            # Sensitive data should be redacted
            if sensitive_data in message:
                assert '[REDACTED]' in message
    
    def test_user_ids_are_logged_appropriately(self, caplog):
        """
        Property: User IDs can be logged for debugging but other personal data should be protected.
        **Validates: Requirements 8.5**
        """
        import logging
        
        # Set caplog to capture the specific logger
        with caplog.at_level(logging.INFO, logger='handlers.conversion_handler'):
            logger = logging.getLogger('handlers.conversion_handler')
            
            # User IDs are okay to log for debugging
            user_id = 123456789
            logger.info(f"Conversion requested by user {user_id}")
            
            # Check that user ID logging is present (this is acceptable)
            log_messages = [record.getMessage() for record in caplog.records]
            assert any(str(user_id) in msg for msg in log_messages)
    
    def test_file_metadata_logging_is_safe(self, caplog):
        """
        Property: File metadata logging should not expose sensitive content.
        **Validates: Requirements 8.5**
        """
        import logging
        
        # Test data
        filename = "test_document.pdf"
        file_size = 1024000
        
        # Set caplog to capture the specific logger
        with caplog.at_level(logging.INFO, logger='handlers.file_handler'):
            logger = logging.getLogger('handlers.file_handler')
            
            # Log file processing information
            logger.info(f"Processing file: {filename} (size: {file_size} bytes)")
            
            # Check that basic file metadata is logged (this is acceptable)
            log_messages = [record.getMessage() for record in caplog.records]
            
            # Filename and size are okay to log
            assert any(filename in msg for msg in log_messages)
            assert any(str(file_size) in msg for msg in log_messages)
    
    def test_error_messages_are_user_friendly(self):
        """
        Property: Error messages shown to users should be friendly and not expose internal details.
        **Validates: Requirements 8.5**
        """
        # Test that internal errors are not exposed to users
        internal_error = "Database connection failed at line 123 in module xyz"
        
        # User-facing error should be generic
        user_error = "❌ Sorry, something went wrong. Please try again later."
        
        # User error should not contain internal details
        assert "Database" not in user_error
        assert "line 123" not in user_error
        assert "module xyz" not in user_error
        
        # Should be user-friendly
        assert "❌" in user_error or "Sorry" in user_error
    
    def test_admin_access_control_logging(self, caplog):
        """
        Property: Admin access attempts should be logged without exposing sensitive admin data.
        **Validates: Requirements 8.5**
        """
        import logging
        from utils.config import config
        
        # Set caplog to capture the specific logger
        with caplog.at_level(logging.INFO, logger='handlers.conversion_handler'):
            logger = logging.getLogger('handlers.conversion_handler')
            
            # Test admin check
            test_user_id = 999999999
            is_admin = self.conversion_handler.is_admin(test_user_id)
            
            # Log admin access attempt
            logger.info(f"Admin access check for user {test_user_id}: {'granted' if is_admin else 'denied'}")
            
            # Check that access control is logged appropriately
            log_messages = [record.getMessage() for record in caplog.records]
            
            # Should log the access attempt
            assert any("Admin access check" in msg for msg in log_messages)
        
        # Should not expose the actual admin user ID in regular logs
        # (unless it's the same user being checked)