"""
Test file handling functionality locally.
"""

import os
import tempfile
from utils.file_utils import file_manager

def test_file_handling():
    """Test the file handling process."""
    print("🧪 Testing file handling...")
    
    # Create a test file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("Test file content")
        test_file_path = f.name
    
    try:
        print(f"📁 Created test file: {test_file_path}")
        
        # Test file type detection
        file_type, mime_type = file_manager.detect_file_type(test_file_path)
        print(f"🔍 Detected type: {file_type.value}, MIME: {mime_type}")
        
        # Test file size validation
        file_size = os.path.getsize(test_file_path)
        is_valid_size = file_manager.validate_file_size(file_size)
        print(f"📏 File size: {file_size} bytes, Valid: {is_valid_size}")
        
        # Test file context creation
        file_context = file_manager.create_file_context(
            user_id=123456789,
            chat_id=123456789,
            file_id="test_file_id",
            file_name="test.txt",
            file_path=test_file_path,
            file_size=file_size
        )
        
        print(f"✅ File context created successfully")
        print(f"   - Type: {file_context.file_type.value}")
        print(f"   - Size: {file_context.file_size}")
        print(f"   - Temp dir: {file_context.temp_dir}")
        print(f"   - File exists: {os.path.exists(file_context.file_path)}")
        
        # Test conversion options
        options = file_manager.get_supported_conversions(file_context.file_type)
        print(f"🔧 Conversion options: {len(options)}")
        
        # Clean up
        file_manager.cleanup_temp_dir(file_context.temp_dir)
        print("🧹 Cleaned up successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Clean up original test file
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

if __name__ == "__main__":
    success = test_file_handling()
    print(f"\n{'✅ Test passed!' if success else '❌ Test failed!'}")