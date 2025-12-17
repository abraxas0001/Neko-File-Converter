"""
Demo script to show file detection and conversion options working.
"""

import os
import tempfile
from utils.file_utils import file_manager
from utils.models import FileType

def create_demo_file(filename: str, content: bytes = b"demo content") -> str:
    """Create a demo file for testing."""
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, filename)
    with open(file_path, 'wb') as f:
        f.write(content)
    return file_path

def demo_file_detection():
    """Demonstrate file detection and conversion options."""
    print("🤖 File Converter Bot - File Detection Demo")
    print("=" * 50)
    
    # Test different file types
    test_files = [
        ("video.mp4", b"demo video content"),
        ("audio.mp3", b"demo audio content"),
        ("image.png", b"demo image content"),
        ("document.pdf", b"demo pdf content"),
        ("unknown.xyz", b"unknown file content")
    ]
    
    for filename, content in test_files:
        print(f"\\n📁 Testing: {filename}")
        
        # Create demo file
        file_path = create_demo_file(filename, content)
        
        try:
            # Detect file type
            file_type, mime_type = file_manager.detect_file_type(file_path)
            
            print(f"   🔍 Detected type: {file_type.value}")
            print(f"   📋 MIME type: {mime_type}")
            
            # Check if supported
            is_supported = file_manager.is_supported_file_type(file_type)
            print(f"   ✅ Supported: {is_supported}")
            
            # Get conversion options
            if is_supported:
                options = file_manager.get_supported_conversions(file_type)
                print(f"   🔧 Conversion options ({len(options)}):")
                for i, option in enumerate(options, 1):
                    print(f"      {i}. {option['text']}")
            else:
                print("   ❌ No conversion options available")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        finally:
            # Cleanup
            try:
                os.remove(file_path)
                os.rmdir(os.path.dirname(file_path))
            except:
                pass
    
    print("\\n" + "=" * 50)
    print("✅ File detection demo completed!")
    print("\\n📊 Summary:")
    print("   • Video files → MP4 conversion, audio extraction, compression")
    print("   • Audio files → MP3/AAC conversion, bitrate adjustment")
    print("   • Image files → PDF conversion, format conversion")
    print("   • PDF files → Image extraction, image merging")
    print("   • Unknown files → Not supported")

if __name__ == "__main__":
    demo_file_detection()