"""
Simple test version of the bot to verify basic functionality.
"""

import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from utils.config import config

# Set up basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def start_command(update: Update, context) -> None:
    """Handle /start command."""
    await update.message.reply_text(
        "🤖 **File Converter Bot Test**\n\n"
        "✅ Bot is running successfully!\n"
        "📁 Send me a file to test file detection.",
        parse_mode='Markdown'
    )

async def handle_file(update: Update, context) -> None:
    """Handle file uploads."""
    try:
        file_obj = None
        file_name = None
        
        if update.message.document:
            file_obj = update.message.document
            file_name = file_obj.file_name or "document"
        elif update.message.photo:
            file_obj = update.message.photo[-1]
            file_name = f"photo_{file_obj.file_id}.jpg"
        elif update.message.video:
            file_obj = update.message.video
            file_name = file_obj.file_name or f"video_{file_obj.file_id}.mp4"
        elif update.message.audio:
            file_obj = update.message.audio
            file_name = file_obj.file_name or f"audio_{file_obj.file_id}.mp3"
        
        if file_obj:
            size_mb = file_obj.file_size / (1024 * 1024)
            await update.message.reply_text(
                f"📁 **File Received:**\n"
                f"Name: `{file_name}`\n"
                f"Size: {size_mb:.2f} MB\n"
                f"File ID: `{file_obj.file_id}`\n\n"
                f"✅ File detection working!",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text("❌ No file detected.")
            
    except Exception as e:
        logger.error(f"Error handling file: {e}")
        await update.message.reply_text("❌ Error processing file.")

def main():
    """Run the test bot."""
    try:
        # Create application
        application = Application.builder().token(config.bot_token).build()
        
        # Add handlers
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(MessageHandler(
            filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO,
            handle_file
        ))
        
        logger.info("Starting test bot...")
        print("🤖 Test bot is starting...")
        print("📱 Go to Telegram and send /start to your bot")
        print("📁 Then try sending a file to test file detection")
        print("⏹️  Press Ctrl+C to stop")
        
        # Run the bot
        application.run_polling(drop_pending_updates=True)
        
    except KeyboardInterrupt:
        print("\\n🛑 Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot error: {e}")
        print(f"❌ Bot error: {e}")

if __name__ == "__main__":
    main()