"""
File handler for the Telegram File Converter Bot.
Handles incoming files and presents conversion options.
"""

import os
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.error import TimedOut, NetworkError
from utils.file_utils import file_manager
from utils.models import FileType
from utils.config import config

logger = logging.getLogger(__name__)

class FileHandler:
    """Handles file uploads and conversion option presentation."""
    
    def __init__(self):
        """Initialize file handler."""
        pass
    
    async def handle_file(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Handle incoming files from users.
        
        Args:
            update: Telegram update object
            context: Bot context
        """
        try:
            user_id = update.effective_user.id
            chat_id = update.effective_chat.id
            
            # Get file information based on message type
            file_obj = None
            file_name = None
            
            if update.message.document:
                file_obj = update.message.document
                file_name = file_obj.file_name or "document"
            elif update.message.photo:
                file_obj = update.message.photo[-1]  # Get highest resolution
                file_name = f"photo_{file_obj.file_id}.jpg"
            elif update.message.video:
                file_obj = update.message.video
                file_name = file_obj.file_name or f"video_{file_obj.file_id}.mp4"
            elif update.message.audio:
                file_obj = update.message.audio
                file_name = file_obj.file_name or f"audio_{file_obj.file_id}.mp3"
            
            if not file_obj:
                await update.message.reply_text("❌ No file detected. Please send a valid file.")
                return
            
            # Check file size
            if not file_manager.validate_file_size(file_obj.file_size):
                max_size_mb = config.max_file_size_mb
                await update.message.reply_text(
                    f"❌ File too large! Maximum size is {max_size_mb}MB.\n"
                    f"Your file is {file_obj.file_size / (1024*1024):.1f}MB."
                )
                return
            
            # Send processing message with retry logic
            processing_msg = None
            for attempt in range(3):
                try:
                    processing_msg = await update.message.reply_text("📥 Processing your file...")
                    break
                except Exception as e:
                    if attempt == 2:  # Last attempt
                        logger.error(f"Failed to send processing message after 3 attempts: {e}")
                        raise
                    logger.warning(f"Attempt {attempt + 1} failed to send message: {e}")
                    await asyncio.sleep(1)  # Wait before retry
            
            # Download file
            try:
                file = await context.bot.get_file(file_obj.file_id)
                logger.info(f"Got file object for {file_name}, size: {file_obj.file_size}")
            except Exception as e:
                logger.error(f"Failed to get file object: {e}")
                await processing_msg.edit_text("❌ Failed to access file. Please try again.")
                return
            
            # Create temp directory if it doesn't exist
            import tempfile
            temp_dir = tempfile.gettempdir()
            
            # Sanitize filename for Windows
            import re
            safe_filename = re.sub(r'[<>:"/\\|?*]', '_', file_name)
            temp_file_path = os.path.join(temp_dir, safe_filename)
            
            try:
                await file.download_to_drive(temp_file_path)
                logger.info(f"Downloaded file to: {temp_file_path}")
                
                # Verify download completed
                if not os.path.exists(temp_file_path):
                    logger.error(f"File not found after download: {temp_file_path}")
                    await processing_msg.edit_text("❌ File download incomplete. Please try again.")
                    return
                
                actual_size = os.path.getsize(temp_file_path)
                logger.info(f"Downloaded file size: {actual_size} bytes")
                
            except Exception as e:
                logger.error(f"Failed to download file: {e}")
                await processing_msg.edit_text(f"❌ Download failed: {str(e)}")
                return
            
            # Generate file hash for shorter callback data (Telegram has 64 byte limit)
            import hashlib
            file_hash = hashlib.md5(file_obj.file_id.encode()).hexdigest()[:8]
            
            # Create file context
            try:
                file_context = file_manager.create_file_context(
                    user_id=user_id,
                    chat_id=chat_id,
                    file_id=file_obj.file_id,
                    file_name=safe_filename,
                    file_path=temp_file_path,
                    file_size=file_obj.file_size
                )
                logger.info(f"Created file context: {file_context.file_type.value}")
            except Exception as e:
                logger.error(f"Failed to create file context: {e}")
                await processing_msg.edit_text("❌ Failed to process file. Please try again.")
                # Clean up downloaded file
                if os.path.exists(temp_file_path):
                    os.remove(temp_file_path)
                return
            
            # Store file context in bot data for later use
            # Use both full file_id and hash for lookup
            context.bot_data[f"file_context_{user_id}_{file_obj.file_id}"] = file_context
            context.bot_data[f"file_context_{user_id}_{file_hash}"] = file_context
            
            # Check if file type is supported
            if not file_manager.is_supported_file_type(file_context.file_type):
                await processing_msg.edit_text(
                    f"❌ Unsupported file type: {file_context.mime_type}\n\n"
                    "Supported formats:\n"
                    "📹 Video: MP4, AVI, MOV, MKV\n"
                    "🎵 Audio: MP3, AAC, WAV, FLAC\n"
                    "🖼️ Images: PNG, JPG, WebP, GIF\n"
                    "📄 Documents: PDF"
                )
                # Clean up
                file_manager.cleanup_temp_dir(file_context.temp_dir)
                return
            
            # Generate conversion options
            conversion_options = file_manager.get_supported_conversions(file_context.file_type)
            
            if not conversion_options:
                await processing_msg.edit_text("❌ No conversion options available for this file type.")
                file_manager.cleanup_temp_dir(file_context.temp_dir)
                return
            
            # Create inline keyboard
            # Note: Telegram callback_data has 64 byte limit, so we use file_hash (generated earlier)
            keyboard = []
            for option in conversion_options:
                # Use shorter callback data to avoid Telegram's 64 byte limit
                callback_data = f"{option['callback_data']}_{file_hash}"
                
                # Ensure callback_data doesn't exceed 64 bytes
                if len(callback_data.encode('utf-8')) > 64:
                    logger.warning(f"Callback data too long: {callback_data}")
                    callback_data = callback_data[:60]  # Truncate if needed
                
                keyboard.append([InlineKeyboardButton(
                    option['text'], 
                    callback_data=callback_data
                )])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Send conversion options
            file_type_emoji = {
                FileType.VIDEO: "📹",
                FileType.AUDIO: "🎵", 
                FileType.IMAGE: "🖼️",
                FileType.DOCUMENT: "📄"
            }
            
            emoji = file_type_emoji.get(file_context.file_type, "📁")
            
            await processing_msg.edit_text(
                f"{emoji} **File received:** `{file_name}`\n"
                f"📊 **Size:** {file_obj.file_size / (1024*1024):.1f}MB\n"
                f"🔍 **Type:** {file_context.file_type.value}\n\n"
                "Choose a conversion option:",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
            
            logger.info(f"File processed for user {user_id}: {file_name} ({file_context.file_type.value})")
            
        except (TimedOut, NetworkError) as e:
            logger.error(f"Network error handling file: {e}")
            
            # Handle network/timeout errors specifically
            error_msg = "❌ **Network Timeout**\n\nThe Telegram servers are slow to respond. Please try again in a moment."
            
            try:
                if 'processing_msg' in locals() and processing_msg:
                    for attempt in range(3):
                        try:
                            await processing_msg.edit_text(error_msg, parse_mode='Markdown')
                            break
                        except (TimedOut, NetworkError):
                            if attempt == 2:
                                logger.error("Failed to send error message after 3 attempts")
                            await asyncio.sleep(1)
                else:
                    await update.message.reply_text(error_msg, parse_mode='Markdown')
            except:
                pass  # If we can't send error message, just log it
            
            # Clean up on error
            if 'file_context' in locals():
                file_manager.cleanup_temp_dir(file_context.temp_dir)
            if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except:
                    pass
                    
        except Exception as e:
            logger.error(f"Error handling file: {e}", exc_info=True)
            
            # Check if it's a button data error
            if "Button_data_invalid" in str(e) or "BUTTON_DATA_INVALID" in str(e):
                error_msg = (
                    "❌ **Button Data Error**\n\n"
                    "The file information is too long for Telegram's limits.\n"
                    "This usually happens with very long filenames.\n\n"
                    "Please try renaming the file to something shorter."
                )
            else:
                # Send detailed error message for debugging
                error_details = str(e)
                if len(error_details) > 100:
                    error_details = error_details[:100] + "..."
                
                error_msg = f"❌ **Processing Error**\n\n`{error_details}`\n\nPlease try again or contact support."
            
            try:
                if 'processing_msg' in locals() and processing_msg:
                    await processing_msg.edit_text(error_msg, parse_mode='Markdown')
                else:
                    await update.message.reply_text(error_msg, parse_mode='Markdown')
            except:
                # Fallback if message editing fails
                try:
                    await update.message.reply_text("❌ Error processing your file. Please try again later.")
                except:
                    pass
            
            # Clean up on error
            if 'file_context' in locals():
                file_manager.cleanup_temp_dir(file_context.temp_dir)
            
            # Also clean up temp file if it exists
            if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except:
                    pass