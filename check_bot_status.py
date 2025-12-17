"""
Check bot status and configuration.
"""

import asyncio
from utils.config import config
from utils.file_utils import file_manager
from telegram import Bot

async def check_bot_status():
    """Check bot configuration and status."""
    print("🔍 Checking bot status...")
    
    # Check configuration
    print(f"📋 Bot token: {config.bot_token[:10]}...")
    print(f"👤 Owner ID: {config.owner_user_id}")
    print(f"📏 Max file size: {config.max_file_size_mb}MB")
    print(f"📁 Temp dir: {config.temp_dir}")
    
    # Check file manager
    print(f"🔧 File manager loaded: {file_manager is not None}")
    
    # Test temp directory creation
    try:
        temp_dir = file_manager.create_temp_dir()
        print(f"✅ Temp dir creation: {temp_dir}")
        file_manager.cleanup_temp_dir(temp_dir)
        print("✅ Temp dir cleanup: OK")
    except Exception as e:
        print(f"❌ Temp dir error: {e}")
    
    # Test bot connection
    try:
        bot = Bot(token=config.bot_token)
        me = await bot.get_me()
        print(f"✅ Bot connection: @{me.username}")
        await bot.close()
    except Exception as e:
        print(f"❌ Bot connection error: {e}")
    
    print("\\n🎯 Status check complete!")

if __name__ == "__main__":
    asyncio.run(check_bot_status())