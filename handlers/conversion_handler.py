"""
Conversion handler for the Telegram File Converter Bot.
Handles conversion option selection and coordinates the conversion process.
"""

import asyncio
import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.error import TimedOut, NetworkError
from utils.config import config

logger = logging.getLogger(__name__)

class ConversionHandler:
    """Handles conversion option selection and processing."""
    
    def __init__(self):
        """Initialize conversion handler."""
        pass
    
    async def _send_message_with_retry(self, query, text, parse_mode='Markdown', max_retries=3):
        """
        Send or edit message with retry logic for network timeouts.
        
        Args:
            query: Callback query object
            text: Message text to send
            parse_mode: Parse mode for message
            max_retries: Maximum number of retry attempts
            
        Returns:
            True if successful, False otherwise
        """
        for attempt in range(max_retries):
            try:
                await query.edit_message_text(text, parse_mode=parse_mode)
                return True
            except (TimedOut, NetworkError) as e:
                if attempt == max_retries - 1:
                    logger.error(f"Failed to send message after {max_retries} attempts: {e}")
                    return False
                logger.warning(f"Attempt {attempt + 1} failed, retrying: {e}")
                await asyncio.sleep(1)
            except Exception as e:
                logger.error(f"Unexpected error sending message: {e}")
                return False
        return False
    
    async def handle_conversion_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Handle user selection of conversion options.
        
        Args:
            update: Telegram update object containing callback query
            context: Bot context
        """
        try:
            query = update.callback_query
            await query.answer()
            
            user_id = update.effective_user.id
            callback_data = query.data
            
            # Parse callback data to get conversion type and file ID
            if '_' not in callback_data:
                await query.edit_message_text("❌ Invalid conversion option.")
                return
            
            conversion_type, file_id = callback_data.rsplit('_', 1)
            
            # Retrieve file context
            context_key = f"file_context_{user_id}_{file_id}"
            file_context = context.bot_data.get(context_key)
            
            if not file_context:
                await query.edit_message_text(
                    "❌ File context not found. Please upload the file again."
                )
                return
            
            # Check if user is authorized (basic check)
            if file_context.user_id != user_id:
                await query.edit_message_text("❌ You can only convert your own files.")
                return
            
            # Update message to show conversion started
            await self._send_message_with_retry(
                query,
                f"🔄 Starting {conversion_type.replace('_', ' ')} conversion...\n"
                f"📁 File: `{file_context.file_name}`\n\n"
                "⏳ This may take a few moments..."
            )
            
            # Perform the actual conversion
            success = await self._perform_conversion(
                conversion_type, file_context, query
            )
            
            if success:
                logger.info(f"Conversion completed successfully for user {user_id}: {conversion_type}")
            else:
                logger.error(f"Conversion failed for user {user_id}: {conversion_type}")
            
            logger.info(f"Conversion requested by user {user_id}: {conversion_type} for {file_context.file_name}")
            
        except Exception as e:
            logger.error(f"Error handling conversion selection: {e}")
            
            if update.callback_query:
                await update.callback_query.edit_message_text(
                    "❌ Error processing conversion request. Please try again."
                )
    
    def is_admin(self, user_id: int) -> bool:
        """
        Check if user has admin privileges.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            True if user is admin, False otherwise
        """
        return user_id == config.owner_user_id
    
    async def _perform_conversion(self, conversion_type: str, file_context, query) -> bool:
        """
        Perform the actual file conversion.
        
        Args:
            conversion_type: Type of conversion to perform
            file_context: File context object
            query: Callback query object
            
        Returns:
            True if successful, False otherwise
        """
        import os
        from converters.video_converter import video_converter
        from converters.audio_converter import audio_converter
        from converters.image_converter import image_converter
        from converters.pdf_converter import pdf_converter
        from utils.file_utils import file_manager
        
        try:
            # Generate output filename
            base_name = os.path.splitext(file_context.file_name)[0]
            output_path = None
            
            # Progress callback
            async def progress_callback(progress: float, message: str):
                try:
                    await query.edit_message_text(
                        f"🔄 **Converting...**\n\n"
                        f"📁 File: `{file_context.file_name}`\n"
                        f"📊 Progress: {progress:.0f}%\n"
                        f"📝 {message}",
                        parse_mode='Markdown'
                    )
                except:
                    pass
            
            # Handle different conversion types
            if conversion_type == 'convert_mp4':
                if not video_converter.is_available():
                    await query.edit_message_text(
                        "❌ **FFmpeg Not Installed**\n\n"
                        "Video conversion requires FFmpeg.\n\n"
                        "**Installation:**\n"
                        "1. Download from: https://ffmpeg.org/download.html\n"
                        "2. Extract and add to PATH\n"
                        "3. Restart the bot",
                        parse_mode='Markdown'
                    )
                    return False
                
                output_path = os.path.join(file_context.temp_dir, f"{base_name}_converted.mp4")
                success = await video_converter.convert_to_mp4(
                    file_context.file_path, output_path, progress_callback
                )
            
            elif conversion_type == 'extract_audio':
                if not video_converter.is_available():
                    await query.edit_message_text(
                        "❌ **FFmpeg Not Installed**\n\n"
                        "Audio extraction requires FFmpeg.\n\n"
                        "**Installation:**\n"
                        "1. Download from: https://ffmpeg.org/download.html\n"
                        "2. Extract and add to PATH\n"
                        "3. Restart the bot",
                        parse_mode='Markdown'
                    )
                    return False
                
                output_path = os.path.join(file_context.temp_dir, f"{base_name}_audio.mp3")
                success = await video_converter.extract_audio(
                    file_context.file_path, output_path, progress_callback
                )
            
            elif conversion_type == 'compress_video':
                if not video_converter.is_available():
                    await query.edit_message_text(
                        "❌ **FFmpeg Not Installed**\n\n"
                        "Video compression requires FFmpeg.\n\n"
                        "**Installation:**\n"
                        "1. Download from: https://ffmpeg.org/download.html\n"
                        "2. Extract and add to PATH\n"
                        "3. Restart the bot",
                        parse_mode='Markdown'
                    )
                    return False
                
                output_path = os.path.join(file_context.temp_dir, f"{base_name}_compressed.mp4")
                success = await video_converter.compress_video(
                    file_context.file_path, output_path, progress_callback
                )
            
            elif conversion_type == 'image_to_pdf':
                output_path = os.path.join(file_context.temp_dir, f"{base_name}.pdf")
                success = await image_converter.convert_to_pdf(
                    file_context.file_path, output_path, progress_callback
                )
            
            elif conversion_type == 'convert_png':
                output_path = os.path.join(file_context.temp_dir, f"{base_name}.png")
                success = await image_converter.convert_format(
                    file_context.file_path, output_path, 'PNG', progress_callback
                )
            
            elif conversion_type == 'convert_jpg':
                output_path = os.path.join(file_context.temp_dir, f"{base_name}.jpg")
                success = await image_converter.convert_format(
                    file_context.file_path, output_path, 'JPEG', progress_callback
                )
            
            elif conversion_type == 'convert_webp':
                output_path = os.path.join(file_context.temp_dir, f"{base_name}.webp")
                success = await image_converter.convert_format(
                    file_context.file_path, output_path, 'WebP', progress_callback
                )
            
            elif conversion_type == 'convert_mp3':
                if not audio_converter.is_available():
                    await query.edit_message_text(
                        "❌ **FFmpeg Not Installed**\n\n"
                        "Audio conversion requires FFmpeg.\n\n"
                        "**Installation:**\n"
                        "1. Download from: https://ffmpeg.org/download.html\n"
                        "2. Extract and add to PATH\n"
                        "3. Restart the bot",
                        parse_mode='Markdown'
                    )
                    return False
                
                output_path = os.path.join(file_context.temp_dir, f"{base_name}.mp3")
                success = await audio_converter.convert_to_mp3(
                    file_context.file_path, output_path, "192k", progress_callback
                )
            
            elif conversion_type == 'convert_aac':
                if not audio_converter.is_available():
                    await query.edit_message_text(
                        "❌ **FFmpeg Not Installed**\n\n"
                        "Audio conversion requires FFmpeg.\n\n"
                        "**Installation:**\n"
                        "1. Download from: https://ffmpeg.org/download.html\n"
                        "2. Extract and add to PATH\n"
                        "3. Restart the bot",
                        parse_mode='Markdown'
                    )
                    return False
                
                output_path = os.path.join(file_context.temp_dir, f"{base_name}.aac")
                success = await audio_converter.convert_to_aac(
                    file_context.file_path, output_path, "128k", progress_callback
                )
            
            elif conversion_type == 'change_bitrate':
                if not audio_converter.is_available():
                    await query.edit_message_text(
                        "❌ **FFmpeg Not Installed**\n\n"
                        "Audio conversion requires FFmpeg.\n\n"
                        "**Installation:**\n"
                        "1. Download from: https://ffmpeg.org/download.html\n"
                        "2. Extract and add to PATH\n"
                        "3. Restart the bot",
                        parse_mode='Markdown'
                    )
                    return False
                
                # Default to 128k bitrate for simplicity
                output_path = os.path.join(file_context.temp_dir, f"{base_name}_128k.mp3")
                success = await audio_converter.change_bitrate(
                    file_context.file_path, output_path, "128k", progress_callback
                )
            
            elif conversion_type == 'pdf_to_images':
                # Check if PDF is password protected
                try:
                    is_protected = await pdf_converter.check_password_protected(file_context.file_path)
                    if is_protected:
                        await query.edit_message_text(
                            "❌ **Password Protected PDF**\n\n"
                            "This PDF is password protected and cannot be processed.\n\n"
                            "Please provide an unprotected PDF file.",
                            parse_mode='Markdown'
                        )
                        return False
                except Exception as e:
                    await query.edit_message_text(
                        f"❌ **PDF Processing Error**\n\n"
                        f"Could not process PDF file: {str(e)}",
                        parse_mode='Markdown'
                    )
                    return False
                
                # Convert PDF to images
                output_files = await pdf_converter.pdf_to_images(
                    file_context.file_path, file_context.temp_dir, progress_callback
                )
                
                if output_files:
                    await query.edit_message_text("📤 Uploading converted images...")
                    
                    # Send all image files
                    for i, img_path in enumerate(output_files):
                        with open(img_path, 'rb') as f:
                            await query.message.reply_document(
                                document=f,
                                filename=os.path.basename(img_path),
                                caption=f"Page {i+1}/{len(output_files)} from {file_context.file_name}"
                            )
                    
                    await query.edit_message_text(
                        f"✅ **PDF Conversion Completed!**\n\n"
                        f"📁 Original: `{file_context.file_name}`\n"
                        f"📦 Created: {len(output_files)} image files\n\n"
                        f"All files sent successfully!",
                        parse_mode='Markdown'
                    )
                    
                    # Clean up
                    file_manager.cleanup_temp_dir(file_context.temp_dir)
                    return True
                else:
                    await query.edit_message_text(
                        "❌ **PDF Conversion Failed**\n\n"
                        "Could not extract images from PDF.\n"
                        "Please try a different PDF file.",
                        parse_mode='Markdown'
                    )
                    return False
            
            elif conversion_type == 'merge_to_pdf':
                await query.edit_message_text(
                    "🚧 **Feature Coming Soon**\n\n"
                    "Image merging to PDF requires multiple images.\n\n"
                    "This feature will be available in a future update.\n"
                    "Currently you can convert single images to PDF.",
                    parse_mode='Markdown'
                )
                return False
            
            else:
                await query.edit_message_text(
                    f"🚧 **Feature Coming Soon**\n\n"
                    f"The `{conversion_type.replace('_', ' ')}` conversion is not yet implemented.\n\n"
                    "Currently available:\n"
                    "• Image to PDF\n"
                    "• Image format conversion (PNG/JPG/WebP)\n"
                    "• PDF to images\n"
                    "• Audio conversions (requires FFmpeg)\n"
                    "• Video conversions (requires FFmpeg)",
                    parse_mode='Markdown'
                )
                return False
            
            # Send the converted file
            if success and output_path and os.path.exists(output_path):
                await query.edit_message_text("📤 Uploading converted file...")
                
                # Send the file
                with open(output_path, 'rb') as f:
                    await query.message.reply_document(
                        document=f,
                        filename=os.path.basename(output_path),
                        caption=f"✅ Conversion completed!\n\n"
                                f"Original: {file_context.file_name}\n"
                                f"Converted: {os.path.basename(output_path)}"
                    )
                
                await query.edit_message_text(
                    f"✅ **Conversion Completed!**\n\n"
                    f"📁 Original: `{file_context.file_name}`\n"
                    f"📦 Converted: `{os.path.basename(output_path)}`\n\n"
                    f"File sent successfully!",
                    parse_mode='Markdown'
                )
                
                # Clean up
                file_manager.cleanup_temp_dir(file_context.temp_dir)
                return True
            else:
                await query.edit_message_text(
                    "❌ **Conversion Failed**\n\n"
                    "The conversion process encountered an error.\n"
                    "Please try again or try a different format.",
                    parse_mode='Markdown'
                )
                return False
                
        except Exception as e:
            logger.error(f"Conversion error: {e}", exc_info=True)
            await query.edit_message_text(
                f"❌ **Conversion Error**\n\n"
                f"`{str(e)}`\n\n"
                "Please try again later.",
                parse_mode='Markdown'
            )
            return False