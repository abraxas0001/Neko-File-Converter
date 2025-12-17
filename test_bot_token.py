"""
Simple script to test if the bot token is valid.
"""

import asyncio
from telegram import Bot
from utils.config import config

async def test_bot_token():
    """Test if the bot token is valid."""
    try:
        bot = Bot(token=config.bot_token)
        me = await bot.get_me()
        print(f"✅ Bot token is valid!")
        print(f"Bot name: {me.first_name}")
        print(f"Bot username: @{me.username}")
        print(f"Bot ID: {me.id}")
        await bot.close()
        return True
    except Exception as e:
        print(f"❌ Bot token test failed: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_bot_token())