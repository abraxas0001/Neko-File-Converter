"""
Progress handler for the Telegram File Converter Bot.
Manages progress notifications to users via Telegram messages.
"""

import logging
from typing import Dict, Optional
from telegram import Bot
from telegram.error import TelegramError
from utils.models import ProgressUpdate, ConversionStatus

logger = logging.getLogger(__name__)

class ProgressHandler:
    """Handles progress notifications to Telegram users."""
    
    def __init__(self, bot: Bot):
        """
        Initialize progress handler.
        
        Args:
            bot: Telegram bot instance
        """
        self.bot = bot
        self._message_ids: Dict[str, int] = {}  # job_id -> message_id mapping
        self._chat_ids: Dict[str, int] = {}     # job_id -> chat_id mapping
    
    async def start_progress_notification(
        self, 
        job_id: str, 
        chat_id: int, 
        initial_message: str = "🔄 Starting conversion..."
    ) -> None:
        """
        Start progress notifications for a job.
        
        Args:
            job_id: Unique job identifier
            chat_id: Telegram chat ID to send updates to
            initial_message: Initial progress message
        """
        try:
            message = await self.bot.send_message(
                chat_id=chat_id,
                text=initial_message,
                parse_mode='Markdown'
            )
            
            self._message_ids[job_id] = message.message_id
            self._chat_ids[job_id] = chat_id
            
            logger.debug(f"Started progress notifications for job {job_id} in chat {chat_id}")
            
        except TelegramError as e:
            logger.error(f"Failed to start progress notification for job {job_id}: {e}")
    
    async def update_progress_message(self, progress_update: ProgressUpdate) -> None:
        """
        Update progress message for a job.
        
        Args:
            progress_update: Progress update information
        """
        job_id = progress_update.job_id
        
        if job_id not in self._message_ids or job_id not in self._chat_ids:
            logger.warning(f"No progress message found for job {job_id}")
            return
        
        try:
            # Format progress message
            message = self._format_progress_message(progress_update)
            
            # Update the message
            await self.bot.edit_message_text(
                chat_id=self._chat_ids[job_id],
                message_id=self._message_ids[job_id],
                text=message,
                parse_mode='Markdown'
            )
            
            logger.debug(f"Updated progress message for job {job_id}: {progress_update.progress}%")
            
        except TelegramError as e:
            # Handle common Telegram errors gracefully
            if "message is not modified" in str(e).lower():
                # Message content is the same, ignore
                pass
            elif "message to edit not found" in str(e).lower():
                # Message was deleted, clean up
                self._cleanup_job_references(job_id)
            else:
                logger.error(f"Failed to update progress message for job {job_id}: {e}")
    
    async def finalize_progress_message(
        self, 
        job_id: str, 
        final_message: str,
        success: bool = True
    ) -> None:
        """
        Send final message and clean up progress tracking.
        
        Args:
            job_id: Job identifier
            final_message: Final message to display
            success: Whether the job completed successfully
        """
        if job_id not in self._message_ids or job_id not in self._chat_ids:
            logger.warning(f"No progress message found for job {job_id}")
            return
        
        try:
            # Update with final message
            emoji = "✅" if success else "❌"
            formatted_message = f"{emoji} {final_message}"
            
            await self.bot.edit_message_text(
                chat_id=self._chat_ids[job_id],
                message_id=self._message_ids[job_id],
                text=formatted_message,
                parse_mode='Markdown'
            )
            
            logger.info(f"Finalized progress message for job {job_id}: {success}")
            
        except TelegramError as e:
            logger.error(f"Failed to finalize progress message for job {job_id}: {e}")
        
        finally:
            # Clean up references
            self._cleanup_job_references(job_id)
    
    def _format_progress_message(self, progress_update: ProgressUpdate) -> str:
        """
        Format progress update into a user-friendly message.
        
        Args:
            progress_update: Progress update to format
            
        Returns:
            Formatted message string
        """
        status_emoji = {
            ConversionStatus.PENDING: "⏳",
            ConversionStatus.PROCESSING: "🔄",
            ConversionStatus.COMPLETED: "✅",
            ConversionStatus.FAILED: "❌"
        }
        
        emoji = status_emoji.get(progress_update.status, "🔄")
        
        # Create progress bar
        progress_bar = self._create_progress_bar(progress_update.progress)
        
        message_parts = [
            f"{emoji} **Conversion Progress**",
            f"",
            f"{progress_bar} {progress_update.progress:.1f}%",
            f"",
            f"📝 {progress_update.message}"
        ]
        
        # Add estimated time if available
        if progress_update.estimated_time and progress_update.status == ConversionStatus.PROCESSING:
            minutes, seconds = divmod(progress_update.estimated_time, 60)
            if minutes > 0:
                time_str = f"{minutes}m {seconds}s"
            else:
                time_str = f"{seconds}s"
            message_parts.append(f"⏱️ Est. time remaining: {time_str}")
        
        return "\n".join(message_parts)
    
    def _create_progress_bar(self, progress: float, length: int = 10) -> str:
        """
        Create a visual progress bar.
        
        Args:
            progress: Progress percentage (0.0 to 100.0)
            length: Length of progress bar in characters
            
        Returns:
            Progress bar string
        """
        filled_length = int(length * progress / 100)
        bar = "█" * filled_length + "░" * (length - filled_length)
        return f"[{bar}]"
    
    def _cleanup_job_references(self, job_id: str) -> None:
        """
        Clean up internal references for a job.
        
        Args:
            job_id: Job identifier to clean up
        """
        if job_id in self._message_ids:
            del self._message_ids[job_id]
        if job_id in self._chat_ids:
            del self._chat_ids[job_id]
        
        logger.debug(f"Cleaned up progress references for job {job_id}")
    
    def get_active_notifications(self) -> Dict[str, Dict[str, int]]:
        """
        Get information about active progress notifications.
        
        Returns:
            Dictionary with job_id -> {chat_id, message_id} mapping
        """
        return {
            job_id: {
                'chat_id': self._chat_ids.get(job_id),
                'message_id': self._message_ids.get(job_id)
            }
            for job_id in self._message_ids.keys()
        }