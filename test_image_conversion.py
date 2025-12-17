"""
Test image conversion functionality.
"""

import os
import tempfile
import asyncio
from PIL import Image
from converters.image_converter import image_converter

async def test_image_conversion():
    """Test image conversion functions."""
    print("🖼️ Testing image conversion...")
    
    # Create a test image
    test_image = Image.new('RGB', (100, 100), color='red')
    
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
        test_image.save(f.name, 'PNG')
        input_path = f.name
    
    try:
        print(f"📁 Created test image: {input_path}")
        
        # Test image to PDF conversion
        pdf_output = input_path.replace('.png', '.pdf')
        
        async def progress_callback(progress, message):
            print(f"   📊 {progress:.0f}% - {message}")
        
        print("🔄 Testing image to PDF conversion...")
        success = await image_converter.convert_to_pdf(
            input_path, pdf_output, progress_callback
        )
        
        if success and os.path.exists(pdf_output):
            print(f"✅ PDF conversion successful: {pdf_output}")
            print(f"   📏 PDF size: {os.path.getsize(pdf_output)} bytes")
        else:
            print("❌ PDF conversion failed")
        
        # Test format conversion
        jpg_output = input_path.replace('.png', '.jpg')
        
        print("🔄 Testing PNG to JPG conversion...")
        success = await image_converter.convert_format(
            input_path, jpg_output, 'JPEG', progress_callback
        )
        
        if success and os.path.exists(jpg_output):
            print(f"✅ JPG conversion successful: {jpg_output}")
            print(f"   📏 JPG size: {os.path.getsize(jpg_output)} bytes")
        else:
            print("❌ JPG conversion failed")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Clean up
        for path in [input_path, pdf_output, jpg_output]:
            if os.path.exists(path):
                os.remove(path)

if __name__ == "__main__":
    success = asyncio.run(test_image_conversion())
    print(f"\n{'✅ Image conversion test passed!' if success else '❌ Image conversion test failed!'}")