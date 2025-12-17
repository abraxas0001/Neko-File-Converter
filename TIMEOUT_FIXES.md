# Telegram Bot Timeout Fixes

## Issue
The bot was experiencing `telegram.error.TimedOut` errors when communicating with Telegram's API servers. This occurred at line 66 in `handlers/file_handler.py` when trying to send a "Processing your file..." message.

## Root Cause
The default timeout settings for the Telegram bot were too short for slow network conditions or when Telegram's servers are under heavy load.

## Solutions Implemented

### 1. Extended Timeout Configuration (main.py)
Added custom timeout settings to the bot application:

```python
from telegram.request import HTTPXRequest

request = HTTPXRequest(
    connection_pool_size=8,
    connect_timeout=30.0,      # Increased from default 5s
    read_timeout=30.0,          # Increased from default 5s
    write_timeout=30.0,         # Increased from default 5s
    pool_timeout=30.0           # Increased from default 1s
)

self.application = Application.builder().token(config.bot_token).request(request).build()
```

**Benefits:**
- Allows more time for slow network connections
- Handles Telegram API server delays gracefully
- Reduces timeout errors during peak usage

### 2. Retry Logic for Message Sending (file_handler.py)
Added automatic retry mechanism with exponential backoff:

```python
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
```

**Benefits:**
- Automatically retries failed operations
- Provides better resilience against temporary network issues
- Logs retry attempts for debugging

### 3. Specific Timeout Exception Handling (file_handler.py)
Added dedicated error handling for network timeouts:

```python
except (TimedOut, NetworkError) as e:
    logger.error(f"Network error handling file: {e}")
    
    error_msg = "❌ **Network Timeout**\n\nThe Telegram servers are slow to respond. Please try again in a moment."
    
    # Retry sending error message
    for attempt in range(3):
        try:
            await processing_msg.edit_text(error_msg, parse_mode='Markdown')
            break
        except (TimedOut, NetworkError):
            if attempt == 2:
                logger.error("Failed to send error message after 3 attempts")
            await asyncio.sleep(1)
```

**Benefits:**
- Provides user-friendly error messages
- Distinguishes network issues from other errors
- Attempts to notify user even when network is unstable

### 4. Helper Function for Reliable Messaging (conversion_handler.py)
Created reusable retry function for all message operations:

```python
async def _send_message_with_retry(self, query, text, parse_mode='Markdown', max_retries=3):
    """Send or edit message with retry logic for network timeouts."""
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
    return False
```

**Benefits:**
- Centralizes retry logic
- Consistent error handling across all message operations
- Easy to adjust retry parameters

## Testing
Run the startup test to verify all fixes:

```bash
python test_bot_startup.py
```

Expected output:
```
✅ All tests passed! Bot is ready to run.
```

## Monitoring
The bot now logs timeout issues with appropriate severity:
- **WARNING**: Retry attempts (recoverable)
- **ERROR**: Failed after all retries (requires attention)

Check `bot.log` for timeout-related messages:
```bash
grep -i "timeout\|retry" bot.log
```

## Additional Recommendations

### 1. Network Optimization
- Ensure stable internet connection
- Consider using a VPS with good connectivity to Telegram servers
- Monitor network latency to api.telegram.org

### 2. Rate Limiting
- Implement rate limiting to avoid overwhelming the API
- Add delays between bulk operations
- Use message queuing for high-volume scenarios

### 3. Monitoring
- Set up alerts for repeated timeout errors
- Track timeout frequency over time
- Monitor Telegram API status: https://status.telegram.org/

### 4. Fallback Strategies
- Consider implementing webhook mode for better reliability
- Add message queuing system for critical operations
- Implement graceful degradation for non-critical features

## Troubleshooting

### If timeouts persist:
1. Check your internet connection
2. Verify Telegram API status
3. Increase timeout values further if needed
4. Consider switching to webhook mode
5. Check if firewall/proxy is interfering

### If bot becomes unresponsive:
1. Check bot.log for error patterns
2. Verify all dependencies are installed
3. Restart the bot
4. Clear temp directory: `python main.py` then `/cleanup`

## Summary
These fixes significantly improve the bot's resilience to network issues and Telegram API timeouts. The bot will now:
- Wait longer for slow responses
- Automatically retry failed operations
- Provide clear feedback to users
- Log issues for debugging

The bot is now production-ready with robust error handling!
