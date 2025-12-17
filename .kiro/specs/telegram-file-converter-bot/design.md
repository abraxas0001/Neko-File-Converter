# Design Document

## Overview

The Telegram File Converter Bot is a Python-based application that provides file conversion services through Telegram's messaging platform. The bot leverages FFmpeg for multimedia processing, Pillow for image operations, and img2pdf for PDF creation. It uses an async architecture with python-telegram-bot v20+ to handle multiple concurrent users efficiently.

## Architecture

The bot follows a modular, event-driven architecture:

```
telegram-file-converter-bot/
├── main.py                 # Entry point and bot initialization
├── handlers/
│   ├── __init__.py
│   ├── file_handler.py     # File reception and type detection
│   ├── conversion_handler.py # Conversion option selection
│   └── progress_handler.py # Progress tracking and updates
├── converters/
│   ├── __init__.py
│   ├── video_converter.py  # Video processing with FFmpeg
│   ├── audio_converter.py  # Audio processing with FFmpeg
│   ├── image_converter.py  # Image processing with Pillow
│   └── pdf_converter.py    # PDF operations
├── utils/
│   ├── __init__.py
│   ├── file_utils.py       # File operations and cleanup
│   ├── progress_tracker.py # Progress monitoring
│   └── config.py           # Configuration management
├── requirements.txt
└── .env                    # Environment variables
```

## Components and Interfaces

### Core Components

1. **Bot Manager** (`main.py`)
   - Initializes the Telegram bot application
   - Registers handlers and middleware
   - Manages bot lifecycle and error handling

2. **File Handler** (`handlers/file_handler.py`)
   - Receives files from users
   - Detects file types using MIME type analysis
   - Creates temporary storage for processing
   - Generates appropriate conversion option buttons

3. **Conversion Handler** (`handlers/conversion_handler.py`)
   - Processes user selection of conversion options
   - Coordinates with appropriate converter modules
   - Manages conversion workflow and error handling

4. **Progress Handler** (`handlers/progress_handler.py`)
   - Tracks conversion progress in real-time
   - Updates user with progress messages
   - Handles completion and error notifications

### Converter Modules

1. **Video Converter** (`converters/video_converter.py`)
   - Interface: `async def convert_video(input_path, output_path, options, progress_callback)`
   - Handles MP4 conversion, audio extraction, compression, resolution changes
   - Uses FFmpeg subprocess calls with progress parsing

2. **Audio Converter** (`converters/audio_converter.py`)
   - Interface: `async def convert_audio(input_path, output_path, format, bitrate, progress_callback)`
   - Supports MP3, AAC conversion and bitrate adjustment
   - Preserves metadata when possible

3. **Image Converter** (`converters/image_converter.py`)
   - Interface: `async def convert_image(input_path, output_path, target_format)`
   - Handles PNG, JPG, WebP conversions using Pillow
   - Manages transparency and quality settings

4. **PDF Converter** (`converters/pdf_converter.py`)
   - Interface: `async def images_to_pdf(image_paths, output_path)`
   - Interface: `async def pdf_to_images(pdf_path, output_dir)`
   - Uses img2pdf for creation and pdf2image for extraction

### Utility Components

1. **File Utils** (`utils/file_utils.py`)
   - Temporary file management
   - Automatic cleanup mechanisms
   - File size and type validation

2. **Progress Tracker** (`utils/progress_tracker.py`)
   - Progress monitoring for long-running operations
   - Callback system for real-time updates
   - Error state management

3. **Config Manager** (`utils/config.py`)
   - Environment variable loading
   - Bot token and owner ID management
   - Security configuration

## Data Models

### File Processing Context
```python
@dataclass
class FileContext:
    user_id: int
    chat_id: int
    file_id: str
    file_name: str
    file_path: str
    file_type: str
    file_size: int
    mime_type: str
    temp_dir: str
    created_at: datetime
```

### Conversion Job
```python
@dataclass
class ConversionJob:
    job_id: str
    context: FileContext
    conversion_type: str
    options: Dict[str, Any]
    status: str  # 'pending', 'processing', 'completed', 'failed'
    progress: float
    output_files: List[str]
    error_message: Optional[str]
```

### Progress Update
```python
@dataclass
class ProgressUpdate:
    job_id: str
    progress: float
    message: str
    status: str
    estimated_time: Optional[int]
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

<function_calls>
<invoke name="prework">
<parameter name="featureName">telegram-file-converter-bot

Property 1: File type detection and storage
*For any* valid file sent to the bot, the file type should be correctly detected and the file should be stored in the temporary directory with preserved filename
**Validates: Requirements 1.1, 1.5**

Property 2: Conversion options match file type
*For any* detected file type, the displayed inline buttons should only show conversion options that are valid for that specific file type
**Validates: Requirements 1.2**

Property 3: File size validation
*For any* file exceeding Telegram size limits, the bot should reject the file and notify the user of the size limitation
**Validates: Requirements 1.3**

Property 4: Unsupported file handling
*For any* file with an unsupported MIME type, the bot should inform the user that the file type is not supported
**Validates: Requirements 1.4**

Property 5: Video conversion format consistency
*For any* video file converted to MP4, the output should always use H.264 codec for video and AAC codec for audio
**Validates: Requirements 2.1**

Property 6: Audio extraction consistency
*For any* video file processed for audio extraction, the output should be a valid MP3 file containing only the audio track
**Validates: Requirements 2.2**

Property 7: Video compression effectiveness
*For any* video file processed for compression, the output file size should be smaller than the input while maintaining acceptable quality metrics
**Validates: Requirements 2.3**

Property 8: Resolution conversion accuracy
*For any* video file converted to a specific resolution (480p or 720p), the output video should have exactly the specified dimensions
**Validates: Requirements 2.4**

Property 9: Audio format conversion consistency
*For any* audio file converted to MP3 or AAC format, the output should be a valid file in the requested format
**Validates: Requirements 3.1, 3.2**

Property 10: Bitrate conversion accuracy
*For any* audio file processed with bitrate change, the output should have exactly the specified bitrate
**Validates: Requirements 3.3**

Property 11: Audio metadata preservation
*For any* audio file conversion, common metadata fields (title, artist, album) should be preserved in the output when possible
**Validates: Requirements 3.4**

Property 12: Image to PDF conversion validity
*For any* image file converted to PDF, the output should be a valid PDF document containing the image
**Validates: Requirements 4.1**

Property 13: Image format conversion consistency
*For any* image converted between PNG, JPG, and WebP formats, the output should be a valid file in the target format
**Validates: Requirements 4.2**

Property 14: Transparency handling in JPG conversion
*For any* image with transparency converted to JPG, the transparent areas should be replaced with a white background
**Validates: Requirements 4.3**

Property 15: PDF to images conversion completeness
*For any* PDF file converted to images, the number of output images should equal the number of pages in the PDF
**Validates: Requirements 5.1**

Property 16: Image merging to PDF consistency
*For any* set of images merged to PDF, the output should be a valid PDF with pages in the same order as the input images
**Validates: Requirements 5.2**

Property 17: Progress tracking monotonicity
*For any* conversion process, progress values should start at 0%, increase monotonically, and reach 100% upon successful completion
**Validates: Requirements 6.1, 6.2, 6.3**

Property 18: Temporary file cleanup
*For any* conversion process (successful or failed), all temporary files associated with that conversion should be deleted after completion
**Validates: Requirements 7.1, 7.2**

Property 19: Error message user-friendliness
*For any* FFmpeg error encountered, the bot should provide a user-friendly error message rather than raw FFmpeg output
**Validates: Requirements 7.3**

Property 20: Access control enforcement
*For any* admin function access attempt, only the specified owner user ID should be granted access
**Validates: Requirements 7.5**

Property 21: Concurrent processing isolation
*For any* multiple simultaneous conversion requests, each should maintain separate progress tracking and not interfere with others
**Validates: Requirements 8.2**

Property 22: Configuration loading security
*For any* bot startup, required environment variables should be loaded securely without exposing sensitive data in logs
**Validates: Requirements 8.3**

Property 23: Privacy-preserving error logging
*For any* error that occurs, the log should contain diagnostic information without exposing user-specific data
**Validates: Requirements 8.5**

## Error Handling

The bot implements comprehensive error handling at multiple levels:

### File Processing Errors
- Invalid file formats are detected early and reported to users
- Corrupted files are handled gracefully with appropriate error messages
- File size limits are enforced before processing begins
- Temporary file creation failures are caught and reported

### Conversion Errors
- FFmpeg errors are parsed and translated to user-friendly messages
- Partial conversions are cleaned up automatically
- Progress tracking continues even when errors occur
- Users receive clear feedback about what went wrong

### System Errors
- Network connectivity issues are handled with retry mechanisms
- Resource exhaustion is detected and reported appropriately
- Bot API errors are logged and handled gracefully
- Configuration errors prevent bot startup with clear error messages

### Recovery Mechanisms
- Automatic cleanup of temporary files on any error
- Progress message updates to reflect error states
- Graceful degradation when optional features fail
- Comprehensive logging for debugging without exposing user data

## Testing Strategy

The bot uses a dual testing approach combining unit tests and property-based tests:

### Unit Testing
- **Framework**: pytest with pytest-asyncio for async testing
- **Coverage**: Specific examples, edge cases, and integration points
- **Focus Areas**:
  - File type detection with known file samples
  - Error handling with specific error conditions
  - Configuration loading with various environment setups
  - Bot command handling with mock Telegram updates

### Property-Based Testing
- **Framework**: Hypothesis for Python property-based testing
- **Configuration**: Minimum 100 iterations per property test
- **Coverage**: Universal properties across all valid inputs
- **Focus Areas**:
  - File conversion correctness across random valid inputs
  - Progress tracking behavior with various file sizes
  - Cleanup behavior across different failure scenarios
  - Access control with random user IDs

### Test Organization
- Each property-based test tagged with format: `**Feature: telegram-file-converter-bot, Property {number}: {property_text}**`
- Each correctness property implemented by a single property-based test
- Unit tests complement property tests by covering specific examples
- Integration tests verify end-to-end workflows with mock Telegram API

### Test Data Management
- Temporary test files created and cleaned up automatically
- Mock Telegram updates for testing bot handlers
- Sample files of various formats for conversion testing
- Corrupted file samples for error handling validation