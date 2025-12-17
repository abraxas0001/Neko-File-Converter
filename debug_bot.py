"""
Debug version of the bot to test file handling.
"""

import asyncio
import logging
import os
import tempfile
import re
from telegram import Update
from telegram.ext import Application, MessageHandler, filters
from utils.config import config
from utils.file_utils import file_manager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def debug_file_handler(update: Update, context) -> None:
    """Debug file handler with detailed logging."""
    try:
        logger.info("=== FILE HANDLER DEBUG START ===")
        
        user_id = update.effective_user.id
        chat_id = update.effective_chat.id
        logger.info(f"User: {user_id}, Chat: {chat_id}")
        
        # Get file information
        file_obj = None
        file_name = None
        
        if update.message.document:
            file_obj = update.message.document
            file_name = file_obj.file_name or "document"
            logger.info(f"Document: {file_name}, Size: {file_obj.file_size}")
        elif update.message.photo:
            file_obj = update.message.photo[-1]
            file_name = f"photo_{file_obj.file_id}.jpg"
            logger.info(f"Photo: {file_name}, Size: {file_obj.file_size}")
        elif update.message.video:
            file_obj = update.message.video
            file_name = file_obj.file_name or f"video_{file_obj.file_id}.mp4"
            logger.info(f"Video: {file_name}, Size: {file_obj.file_size}")
        elif update.message.audio:
            file_obj = update.message.audio
            file_name = file_obj.file_name or f"audio_{file_obj.file_id}.mp3"
            logger.info(f"Audio: {file_name}, Size: {file_obj.file_size}")
        
        if not file_obj:
            await update.message.reply_text("❌ No file detected")
            return
        
        # Check file size
        logger.info(f"Checking file size: {file_obj.file_size} bytes")
        if not file_manager.validate_file_size(file_obj.file_size):
            max_size_mb = config.max_file_size_mb
            await update.message.reply_text(f"❌ File too large! Max: {max_size_mb}MB")
            return
        
        # Send processing message
        processing_msg = await update.message.reply_text("📥 Processing...")
        
        # Download file
        logger.info("Getting file from Telegram...")
        file = await context.bot.get_file(file_obj.file_id)
        logger.info(f"Got file object: {file.file_path}")
        
        # Create safe filename
        safe_filename = re.sub(r'[<>:"/\\\\|?*]', '_', file_name)
        temp_dir = tempfile.gettempdir()
        temp_file_path = os.path.join(temp_dir, safe_filename)
        
        logger.info(f"Downloading to: {temp_file_path}")
        await file.download_to_drive(temp_file_path)
        
        # Verify download
        if os.path.exists(temp_file_path):
            actual_size = os.path.getsize(temp_file_path)
            logger.info(f"Download successful! Size: {actual_size} bytes")
            
            # Test file type detection
            file_type, mime_type = file_manager.detect_file_type(temp_file_path)
            logger.info(f"Detected: {file_type.value}, MIME: {mime_type}")
            
            await processing_msg.edit_text(
                f"✅ **File processed successfully!**\\n"
                f"📁 Name: `{file_name}`\\n"
                f"📊 Size: {actual_size} bytes\\n"
                f"🔍 Type: {file_type.value}\\n"
                f"📋 MIME: {mime_type}",
                parse_mode='Markdown'
            )
            
            # Clean up
            os.remove(temp_file_path)
            logger.info("Cleaned up temp file")
            
        else:
            logger.error("File not found after download!")
            await processing_msg.edit_text("❌ Download verification failed")
        
        logger.info("=== FILE HANDLER DEBUG END ===")
        
    except Exception as e:
        logger.error(f"DEBUG ERROR: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Debug Error: {str(e)}")

def main():
    """Run debug bot."""
    try:
        application = Application.builder().token(config.bot_token).build()
        
        # Add file handler
        application.add_handler(MessageHandler(
            filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO,
            debug_file_handler
        ))
        
        logger.info("Starting debug bot...")
        print("🐛 Debug bot starting...")
        print("📁 Send a file to test the handling process")
        print("⏹️  Press Ctrl+C to stop")
        
        application.run_polling(drop_pending_updates=True)
        
    except KeyboardInterrupt:
        print("\\n🛑 Debug bot stopped")
    except Exception as e:
        logger.error(f"Debug bot error: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()