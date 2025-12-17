"""
Telegram File Converter Bot - Main Entry Point
A bot that converts files between various formats using FFmpeg, Pillow, and other tools.
"""

import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters
from utils.config import config
from handlers.file_handler import FileHandler
from handlers.conversion_handler import ConversionHandler

# Set up logging
config.setup_logging()
logger = logging.getLogger(__name__)

class TelegramFileConverterBot:
    """Main bot application class."""
    
    def __init__(self):
        """Initialize the bot application."""
        self.application = None
        self.file_handler = FileHandler()
        self.conversion_handler = ConversionHandler()
    
    async def start_command(self, update: Update, context) -> None:
        """Handle /start command."""
        welcome_message = (
            "🤖 **Welcome to File Converter Bot!**\n\n"
            "I can help you convert files between different formats:\n\n"
            "📹 **Video**: Convert to MP4, extract audio, compress, change resolution\n"
            "🎵 **Audio**: Convert to MP3/AAC, change bitrate\n"
            "🖼️ **Images**: Convert formats, create PDFs\n"
            "📄 **PDFs**: Extract images, merge images to PDF\n\n"
            "Just send me a file and I'll show you the available conversion options!"
        )
        
        await update.message.reply_text(
            welcome_message,
            parse_mode='Markdown'
        )
    
    async def help_command(self, update: Update, context) -> None:
        """Handle /help command."""
        help_message = (
            "🔧 **How to use this bot:**\n\n"
            "1️⃣ Send me any supported file\n"
            "2️⃣ Choose conversion option from the buttons\n"
            "3️⃣ Wait for processing to complete\n"
            "4️⃣ Download your converted file!\n\n"
            "**Supported formats:**\n"
            "• Video: MP4, AVI, MOV, MKV, etc.\n"
            "• Audio: MP3, AAC, WAV, FLAC, etc.\n"
            "• Images: PNG, JPG, WebP, GIF, etc.\n"
            "• Documents: PDF\n\n"
            "**File size limit:** 2GB\n\n"
            "Need help? Contact the bot owner!"
        )
        
        await update.message.reply_text(
            help_message,
            parse_mode='Markdown'
        )
    
    async def stats_command(self, update: Update, context) -> None:
        """Handle /stats command (admin only)."""
        user_id = update.effective_user.id
        
        # Check if user is admin
        if user_id != config.owner_user_id:
            await update.message.reply_text("❌ This command is only available to the bot owner.")
            return
        
        # Get system stats
        import psutil
        import os
        from utils.file_utils import file_manager
        
        # Memory usage
        memory = psutil.virtual_memory()
        
        # Disk usage
        disk = psutil.disk_usage('.')
        
        # Temp directory size
        temp_size = 0
        temp_files = 0
        if os.path.exists(config.temp_dir):
            for root, dirs, files in os.walk(config.temp_dir):
                temp_files += len(files)
                for file in files:
                    try:
                        temp_size += os.path.getsize(os.path.join(root, file))
                    except:
                        pass
        
        stats_message = (
            f"📊 **Bot Statistics**\n\n"
            f"💾 **Memory Usage:**\n"
            f"   Used: {memory.used / (1024**3):.1f}GB / {memory.total / (1024**3):.1f}GB\n"
            f"   Available: {memory.available / (1024**3):.1f}GB\n\n"
            f"💿 **Disk Usage:**\n"
            f"   Used: {disk.used / (1024**3):.1f}GB / {disk.total / (1024**3):.1f}GB\n"
            f"   Free: {disk.free / (1024**3):.1f}GB\n\n"
            f"📁 **Temp Directory:**\n"
            f"   Files: {temp_files}\n"
            f"   Size: {temp_size / (1024**2):.1f}MB\n\n"
            f"⚙️ **Configuration:**\n"
            f"   Max file size: {config.max_file_size_mb}MB\n"
            f"   Temp dir: `{config.temp_dir}`"
        )
        
        await update.message.reply_text(stats_message, parse_mode='Markdown')
    
    async def cleanup_command(self, update: Update, context) -> None:
        """Handle /cleanup command (admin only)."""
        user_id = update.effective_user.id
        
        # Check if user is admin
        if user_id != config.owner_user_id:
            await update.message.reply_text("❌ This command is only available to the bot owner.")
            return
        
        # Clean up temp directory
        import shutil
        import os
        
        cleaned_files = 0
        cleaned_size = 0
        
        if os.path.exists(config.temp_dir):
            for root, dirs, files in os.walk(config.temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        file_size = os.path.getsize(file_path)
                        os.remove(file_path)
                        cleaned_files += 1
                        cleaned_size += file_size
                    except Exception as e:
                        logger.warning(f"Could not remove {file_path}: {e}")
                
                # Remove empty directories
                for dir in dirs:
                    dir_path = os.path.join(root, dir)
                    try:
                        if not os.listdir(dir_path):  # Empty directory
                            os.rmdir(dir_path)
                    except:
                        pass
        
        await update.message.reply_text(
            f"🧹 **Cleanup Completed**\n\n"
            f"📁 Files removed: {cleaned_files}\n"
            f"💾 Space freed: {cleaned_size / (1024**2):.1f}MB",
            parse_mode='Markdown'
        )
    
    async def health_command(self, update: Update, context) -> None:
        """Handle /health command."""
        from converters.video_converter import video_converter
        from converters.audio_converter import audio_converter
        from converters.image_converter import image_converter
        from converters.pdf_converter import pdf_converter
        
        # Check component health
        health_status = {
            "bot": "✅ Online",
            "image_converter": "✅ Available",
            "pdf_converter": "✅ Available",
            "video_converter": "✅ Available" if video_converter.is_available() else "❌ FFmpeg not found",
            "audio_converter": "✅ Available" if audio_converter.is_available() else "❌ FFmpeg not found",
        }
        
        # Check temp directory
        import os
        temp_status = "✅ Accessible" if os.path.exists(config.temp_dir) else "❌ Not accessible"
        
        health_message = (
            f"🏥 **Bot Health Check**\n\n"
            f"🤖 Bot Status: {health_status['bot']}\n"
            f"🖼️ Image Converter: {health_status['image_converter']}\n"
            f"📄 PDF Converter: {health_status['pdf_converter']}\n"
            f"📹 Video Converter: {health_status['video_converter']}\n"
            f"🎵 Audio Converter: {health_status['audio_converter']}\n"
            f"📁 Temp Directory: {temp_status}\n\n"
            f"⚙️ **Configuration:**\n"
            f"Max file size: {config.max_file_size_mb}MB\n"
            f"Log level: {config.log_level}"
        )
        
        await update.message.reply_text(health_message, parse_mode='Markdown')
    
    async def error_handler(self, update: Update, context) -> None:
        """Handle errors that occur during bot operation."""
        logger.error(f"Exception while handling an update: {context.error}")
        
        # Parse error for user-friendly message
        from utils.error_parser import error_parser
        user_friendly_error = error_parser.get_user_friendly_error(str(context.error))
        
        # Don't expose internal errors to users
        if update and update.effective_message:
            await update.effective_message.reply_text(
                f"❌ {user_friendly_error}\n\nPlease try again later."
            )
    
    def setup_handlers(self) -> None:
        """Set up all bot handlers."""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("cleanup", self.cleanup_command))
        self.application.add_handler(CommandHandler("health", self.health_command))
        
        # File handler for all document, photo, video, and audio messages
        self.application.add_handler(MessageHandler(
            filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO,
            self.file_handler.handle_file
        ))
        
        # Callback query handler for conversion options
        self.application.add_handler(CallbackQueryHandler(
            self.conversion_handler.handle_conversion_selection
        ))
        
        # Error handler
        self.application.add_error_handler(self.error_handler)
    
    async def post_init(self, application: Application) -> None:
        """Post-initialization setup."""
        logger.info("Bot initialized successfully")
        logger.info(f"Bot username: @{application.bot.username}")
    
    async def shutdown(self) -> None:
        """Graceful shutdown handler."""
        logger.info("Shutting down bot...")
        
        # Clean up temp files
        try:
            from utils.file_utils import file_manager
            import shutil
            import os
            
            if os.path.exists(config.temp_dir):
                shutil.rmtree(config.temp_dir)
                logger.info("Cleaned up temporary files")
        except Exception as e:
            logger.warning(f"Error during cleanup: {e}")
        
        logger.info("Bot shutdown complete")
    
    def run(self) -> None:
        """Run the bot."""
        try:
            # Create application with custom timeout settings
            from telegram.request import HTTPXRequest
            
            # Configure request with longer timeouts
            request = HTTPXRequest(
                connection_pool_size=8,
                connect_timeout=30.0,
                read_timeout=30.0,
                write_timeout=30.0,
                pool_timeout=30.0
            )
            
            self.application = Application.builder().token(config.bot_token).request(request).build()
            
            # Set up handlers
            self.setup_handlers()
            
            # Set post-init callback
            self.application.post_init = self.post_init
            
            # Set shutdown callback
            self.application.post_shutdown = self.shutdown
            
            logger.info("Starting Telegram File Converter Bot...")
            
            # Run the bot
            self.application.run_polling(
                allowed_updates=Update.ALL_TYPES,
                drop_pending_updates=True
            )
            
        except Exception as e:
            logger.error(f"Failed to start bot: {e}")
            raise

def main():
    """Main entry point."""
    try:
        bot = TelegramFileConverterBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot crashed: {e}")
        raise

if __name__ == "__main__":
    main()