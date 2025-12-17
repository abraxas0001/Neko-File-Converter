"""
Progress tracking system for the Telegram File Converter Bot.
Handles real-time progress updates for conversion operations.
"""

import asyncio
import logging
from typing import Dict, Callable, Optional, Any
from datetime import datetime
from utils.models import ProgressUpdate, ConversionStatus

logger = logging.getLogger(__name__)

class ProgressTracker:
    """Manages progress tracking for conversion jobs."""
    
    def __init__(self):
        """Initialize progress tracker."""
        self._jobs: Dict[str, ProgressUpdate] = {}
        self._callbacks: Dict[str, Callable] = {}
        self._lock = asyncio.Lock()
    
    async def start_job(self, job_id: str, callback: Callable[[ProgressUpdate], None]) -> None:
        """
        Start tracking progress for a job.
        
        Args:
            job_id: Unique identifier for the job
            callback: Function to call when progress updates
        """
        async with self._lock:
            progress_update = ProgressUpdate(
                job_id=job_id,
                progress=0.0,
                message="Starting conversion...",
                status=ConversionStatus.PENDING
            )
            
            self._jobs[job_id] = progress_update
            self._callbacks[job_id] = callback
            
            # Send initial progress update
            await self._notify_callback(job_id, progress_update)
            
            logger.info(f"Started progress tracking for job {job_id}")
    
    async def update_progress(
        self, 
        job_id: str, 
        progress: float, 
        message: str,
        status: ConversionStatus = ConversionStatus.PROCESSING,
        estimated_time: Optional[int] = None
    ) -> None:
        """
        Update progress for a job.
        
        Args:
            job_id: Job identifier
            progress: Progress percentage (0.0 to 100.0)
            message: Progress message
            status: Current job status
            estimated_time: Estimated time remaining in seconds
        """
        async with self._lock:
            if job_id not in self._jobs:
                logger.warning(f"Attempted to update progress for unknown job {job_id}")
                return
            
            # Ensure progress is monotonic (never goes backwards)
            current_progress = self._jobs[job_id].progress
            if progress < current_progress and status == ConversionStatus.PROCESSING:
                logger.warning(f"Progress went backwards for job {job_id}: {current_progress} -> {progress}")
                progress = current_progress
            
            # Clamp progress to valid range
            progress = max(0.0, min(100.0, progress))
            
            progress_update = ProgressUpdate(
                job_id=job_id,
                progress=progress,
                message=message,
                status=status,
                estimated_time=estimated_time
            )
            
            self._jobs[job_id] = progress_update
            
            # Notify callback
            await self._notify_callback(job_id, progress_update)
            
            logger.debug(f"Updated progress for job {job_id}: {progress}% - {message}")
    
    async def complete_job(self, job_id: str, message: str = "Conversion completed!") -> None:
        """
        Mark a job as completed.
        
        Args:
            job_id: Job identifier
            message: Completion message
        """
        await self.update_progress(
            job_id=job_id,
            progress=100.0,
            message=message,
            status=ConversionStatus.COMPLETED
        )
        
        logger.info(f"Completed job {job_id}")
    
    async def fail_job(self, job_id: str, error_message: str) -> None:
        """
        Mark a job as failed.
        
        Args:
            job_id: Job identifier
            error_message: Error description
        """
        await self.update_progress(
            job_id=job_id,
            progress=0.0,
            message=f"❌ {error_message}",
            status=ConversionStatus.FAILED
        )
        
        logger.error(f"Failed job {job_id}: {error_message}")
    
    async def cleanup_job(self, job_id: str) -> None:
        """
        Clean up tracking data for a completed job.
        
        Args:
            job_id: Job identifier
        """
        async with self._lock:
            if job_id in self._jobs:
                del self._jobs[job_id]
            if job_id in self._callbacks:
                del self._callbacks[job_id]
            
            logger.debug(f"Cleaned up job {job_id}")
    
    async def get_job_progress(self, job_id: str) -> Optional[ProgressUpdate]:
        """
        Get current progress for a job.
        
        Args:
            job_id: Job identifier
            
        Returns:
            ProgressUpdate object or None if job not found
        """
        async with self._lock:
            return self._jobs.get(job_id)
    
    async def get_active_jobs(self) -> Dict[str, ProgressUpdate]:
        """
        Get all active jobs.
        
        Returns:
            Dictionary of job_id -> ProgressUpdate
        """
        async with self._lock:
            return self._jobs.copy()
    
    async def _notify_callback(self, job_id: str, progress_update: ProgressUpdate) -> None:
        """
        Notify the callback function for a job.
        
        Args:
            job_id: Job identifier
            progress_update: Progress update to send
        """
        callback = self._callbacks.get(job_id)
        if callback:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(progress_update)
                else:
                    callback(progress_update)
            except Exception as e:
                logger.error(f"Error in progress callback for job {job_id}: {e}")

# Global progress tracker instance
progress_tracker = ProgressTracker()