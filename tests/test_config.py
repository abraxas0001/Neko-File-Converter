"""
Property-based tests for configuration loading.
**Feature: telegram-file-converter-bot, Property 22: Configuration loading security**
"""

import os
import pytest
from hypothesis import given, strategies as st
from utils.config import Config

class TestConfigurationLoading:
    """Test configuration loading security and validation."""
    
    def setup_method(self):
        """Set up test environment."""
        # Store original environment variables
        self.original_env = {}
        for key in ['BOT_TOKEN', 'OWNER_USER_ID', 'MAX_FILE_SIZE_MB', 'TEMP_DIR', 'LOG_LEVEL']:
            self.original_env[key] = os.getenv(key)
    
    def teardown_method(self):
        """Restore original environment."""
        for key, value in self.original_env.items():
            if value is not None:
                os.environ[key] = value
            elif key in os.environ:
                del os.environ[key]
    
    @given(
        bot_token=st.text(min_size=10, max_size=100, alphabet=st.characters(blacklist_characters='\x00')),
        owner_id=st.integers(min_value=1, max_value=999999999)
    )
    def test_valid_configuration_loads_successfully(self, bot_token, owner_id):
        """
        Property: For any valid bot token and owner ID, configuration should load without errors.
        **Validates: Requirements 8.3**
        """
        # Set valid environment variables
        os.environ['BOT_TOKEN'] = bot_token
        os.environ['OWNER_USER_ID'] = str(owner_id)
        
        # Configuration should load successfully
        config = Config()
        
        assert config.bot_token == bot_token
        assert config.owner_user_id == owner_id
        assert isinstance(config.max_file_size_mb, int)
        assert isinstance(config.temp_dir, str)
        assert config.log_level in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    
    def test_missing_bot_token_raises_error(self):
        """
        Property: Configuration should fail when BOT_TOKEN is missing.
        **Validates: Requirements 8.3**
        """
        # Remove bot token
        if 'BOT_TOKEN' in os.environ:
            del os.environ['BOT_TOKEN']
        os.environ['OWNER_USER_ID'] = '123456789'
        
        with pytest.raises(ValueError, match="Missing required environment variables.*BOT_TOKEN"):
            Config()
    
    def test_missing_owner_id_raises_error(self):
        """
        Property: Configuration should fail when OWNER_USER_ID is missing.
        **Validates: Requirements 8.3**
        """
        # Remove owner ID
        os.environ['BOT_TOKEN'] = 'test_token'
        if 'OWNER_USER_ID' in os.environ:
            del os.environ['OWNER_USER_ID']
        
        with pytest.raises(ValueError, match="Missing required environment variables.*OWNER_USER_ID"):
            Config()
    
    @given(invalid_owner_id=st.text(alphabet=st.characters(blacklist_characters='\x00')).filter(lambda x: not x.isdigit() and x != ''))
    def test_invalid_owner_id_raises_error(self, invalid_owner_id):
        """
        Property: Configuration should fail when OWNER_USER_ID is not a valid integer.
        **Validates: Requirements 8.3**
        """
        os.environ['BOT_TOKEN'] = 'test_token'
        os.environ['OWNER_USER_ID'] = invalid_owner_id
        
        with pytest.raises(ValueError, match="OWNER_USER_ID must be a valid integer"):
            Config()
    
    @given(
        max_size=st.integers(min_value=1, max_value=1000),
        temp_dir=st.text(min_size=1, max_size=50, alphabet=st.characters(blacklist_characters='\x00')),
        log_level=st.sampled_from(['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'])
    )
    def test_optional_configuration_parameters(self, max_size, temp_dir, log_level):
        """
        Property: Optional configuration parameters should have sensible defaults or accept valid values.
        **Validates: Requirements 8.3**
        """
        os.environ['BOT_TOKEN'] = 'test_token'
        os.environ['OWNER_USER_ID'] = '123456789'
        os.environ['MAX_FILE_SIZE_MB'] = str(max_size)
        os.environ['TEMP_DIR'] = temp_dir
        os.environ['LOG_LEVEL'] = log_level
        
        config = Config()
        
        assert config.max_file_size_mb == max_size
        assert config.temp_dir == temp_dir
        assert config.log_level == log_level.upper()
    
    def test_configuration_does_not_expose_sensitive_data_in_logs(self, caplog):
        """
        Property: Configuration setup should not expose sensitive data in logs.
        **Validates: Requirements 8.3**
        """
        os.environ['BOT_TOKEN'] = 'secret_bot_token_12345'
        os.environ['OWNER_USER_ID'] = '123456789'
        
        config = Config()
        config.setup_logging()
        
        # Check that bot token is not in any log messages
        for record in caplog.records:
            assert 'secret_bot_token_12345' not in record.getMessage()
    
    def test_default_values_are_reasonable(self):
        """
        Property: Default configuration values should be reasonable for production use.
        **Validates: Requirements 8.3**
        """
        os.environ['BOT_TOKEN'] = 'test_token'
        os.environ['OWNER_USER_ID'] = '123456789'
        
        # Remove optional environment variables to test defaults
        for key in ['MAX_FILE_SIZE_MB', 'TEMP_DIR', 'LOG_LEVEL', 'FFMPEG_TIMEOUT', 'VIDEO_QUALITY', 'AUDIO_BITRATE']:
            if key in os.environ:
                del os.environ[key]
        
        config = Config()
        
        # Verify reasonable defaults
        assert config.max_file_size_mb == 2048  # 2GB for large file processing
        assert config.temp_dir == './temp'
        assert config.log_level == 'INFO'
        assert config.ffmpeg_timeout == 300  # 5 minutes
        assert config.video_quality == 23  # Good quality/size balance
        assert config.audio_bitrate == '128k'  # Standard bitrate