"""
Data models for the Telegram File Converter Bot.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum

class FileType(Enum):
    """Supported file types for conversion."""
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "image"
    DOCUMENT = "document"
    UNSUPPORTED = "unsupported"

class ConversionStatus(Enum):
    """Status of conversion jobs."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class FileContext:
    """Context information for uploaded files."""
    user_id: int
    chat_id: int
    file_id: str
    file_name: str
    file_path: str
    file_type: FileType
    file_size: int
    mime_type: str
    temp_dir: str
    created_at: datetime

@dataclass
class ConversionJob:
    """Represents a file conversion job."""
    job_id: str
    context: FileContext
    conversion_type: str
    options: Dict[str, Any]
    status: ConversionStatus
    progress: float
    output_files: List[str]
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

@dataclass
class ProgressUpdate:
    """Progress update information."""
    job_id: str
    progress: float
    message: str
    status: ConversionStatus
    estimated_time: Optional[int] = None