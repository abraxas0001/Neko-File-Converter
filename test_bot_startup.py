"""
Quick test to verify bot can start without errors.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """Test that all imports work."""
    print("Testing imports...")
    try:
        from main import TelegramFileConverterBot
        from handlers.file_handler import FileHandler
        from handlers.conversion_handler import ConversionHandler
        from utils.config import config
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_bot_initialization():
    """Test that bot can be initialized."""
    print("\nTesting bot initialization...")
    try:
        from main import TelegramFileConverterBot
        bot = TelegramFileConverterBot()
        print("✅ Bot initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Bot initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_configuration():
    """Test configuration loading."""
    print("\nTesting configuration...")
    try:
        from utils.config import config
        print(f"  Bot token: {'*' * 20} (hidden)")
        print(f"  Owner ID: {config.owner_user_id}")
        print(f"  Max file size: {config.max_file_size_mb}MB")
        print(f"  Temp dir: {config.temp_dir}")
        print(f"  Log level: {config.log_level}")
        print("✅ Configuration loaded successfully")
        return True
    except Exception as e:
        print(f"❌ Configuration failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 50)
    print("Bot Startup Test")
    print("=" * 50)
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Configuration", test_configuration()))
    results.append(("Bot Initialization", test_bot_initialization()))
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print("=" * 50)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n✅ All tests passed! Bot is ready to run.")
        print("\nTo start the bot, run: python main.py")
    else:
        print("\n❌ Some tests failed. Please fix the issues before running the bot.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
