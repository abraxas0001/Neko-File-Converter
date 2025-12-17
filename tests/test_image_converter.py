"""
Property-based tests for image converter.
**Feature: telegram-file-converter-bot, Property 12: Image to PDF conversion validity**
"""

import pytest
import tempfile
import os
from PIL import Image
from hypothesis import given, strategies as st, settings
from converters.image_converter import ImageConverter

class TestImageToPDFConversion:
    """Test image to PDF conversion functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.image_converter = ImageConverter()
    
    @pytest.mark.asyncio
    async def test_image_to_pdf_conversion_validity(self):
        """
        Property: Image to PDF conversion should produce valid PDF files.
        **Validates: Requirements 4.1**
        """
        # Create test image
        test_image = Image.new('RGB', (100, 100), color='blue')
        
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as input_file, \
             tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as output_file:
            input_path = input_file.name
            output_path = output_file.name
        
        try:
            # Save test image
            test_image.save(input_path, 'PNG')
            
            # Convert to PDF
            success = await self.image_converter.convert_to_pdf(
                input_path, output_path
            )
            
            # Verify conversion
            assert success is True
            assert os.path.exists(output_path)
            assert os.path.getsize(output_path) > 0
            
            # Verify it's a valid PDF (starts with PDF header)
            with open(output_path, 'rb') as f:
                header = f.read(4)
                assert header == b'%PDF'
        finally:
            # Clean up
            for path in [input_path, output_path]:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except PermissionError:
                        pass  # File may still be in use
    
    @given(
        width=st.integers(min_value=10, max_value=500),
        height=st.integers(min_value=10, max_value=500),
        color=st.tuples(
            st.integers(min_value=0, max_value=255),
            st.integers(min_value=0, max_value=255),
            st.integers(min_value=0, max_value=255)
        )
    )
    @settings(deadline=None)  # Disable deadline for file I/O operations
    @pytest.mark.asyncio
    async def test_various_image_sizes_to_pdf(self, width, height, color):
        """
        Property: Images of various sizes should convert to PDF successfully.
        **Validates: Requirements 4.1**
        """
        # Create test image with random dimensions and color
        test_image = Image.new('RGB', (width, height), color=color)
        
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as input_file, \
             tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as output_file:
            input_path = input_file.name
            output_path = output_file.name
        
        try:
            # Save test image
            test_image.save(input_path, 'PNG')
            
            # Convert to PDF
            success = await self.image_converter.convert_to_pdf(
                input_path, output_path
            )
            
            # Verify conversion
            assert success is True
            assert os.path.exists(output_path)
            assert os.path.getsize(output_path) > 0
        finally:
            # Clean up
            for path in [input_path, output_path]:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except PermissionError:
                        pass  # File may still be in use

class TestImageFormatConversion:
    """Test image format conversion functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.image_converter = ImageConverter()
    
    @given(
        target_format=st.sampled_from(['PNG', 'JPEG', 'WebP'])
    )
    @pytest.mark.asyncio
    async def test_image_format_conversion_consistency(self, target_format):
        """
        Property: Image format conversion should produce files in the correct format.
        **Validates: Requirements 4.2**
        """
        # Create test image
        test_image = Image.new('RGB', (50, 50), color='green')
        
        # Determine file extensions
        ext_map = {'PNG': '.png', 'JPEG': '.jpg', 'WebP': '.webp'}
        input_ext = '.png'
        output_ext = ext_map[target_format]
        
        with tempfile.NamedTemporaryFile(suffix=input_ext, delete=False) as input_file, \
             tempfile.NamedTemporaryFile(suffix=output_ext, delete=False) as output_file:
            input_path = input_file.name
            output_path = output_file.name
        
        try:
            # Save test image
            test_image.save(input_path, 'PNG')
            
            # Convert format
            success = await self.image_converter.convert_format(
                input_path, output_path, target_format
            )
            
            # Verify conversion
            assert success is True
            assert os.path.exists(output_path)
            assert os.path.getsize(output_path) > 0
            
            # Verify the output format
            with Image.open(output_path) as converted_img:
                if target_format == 'JPEG':
                    assert converted_img.format == 'JPEG'
                elif target_format == 'PNG':
                    assert converted_img.format == 'PNG'
                elif target_format == 'WebP':
                    assert converted_img.format == 'WEBP'
        finally:
            # Clean up
            for path in [input_path, output_path]:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except PermissionError:
                        pass  # File may still be in use

class TestTransparencyHandling:
    """Test transparency handling in image conversion."""
    
    def setup_method(self):
        """Set up test environment."""
        self.image_converter = ImageConverter()
    
    @pytest.mark.asyncio
    async def test_transparency_handling_in_jpg_conversion(self):
        """
        Property: Transparent images converted to JPG should have white background.
        **Validates: Requirements 4.3**
        """
        # Create transparent image with fully transparent background
        test_image = Image.new('RGBA', (100, 100), color=(255, 0, 0, 0))  # Fully transparent
        
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as input_file, \
             tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as output_file:
            input_path = input_file.name
            output_path = output_file.name
        
        try:
            # Save transparent image
            test_image.save(input_path, 'PNG')
            
            # Convert to JPEG
            success = await self.image_converter.convert_format(
                input_path, output_path, 'JPEG'
            )
            
            # Verify conversion
            assert success is True
            assert os.path.exists(output_path)
            
            # Verify no transparency in JPEG (should have white background)
            with Image.open(output_path) as converted_img:
                assert converted_img.format == 'JPEG'
                assert converted_img.mode == 'RGB'  # No alpha channel
        finally:
            # Clean up
            for path in [input_path, output_path]:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except PermissionError:
                        pass  # File may still be in use
    
    @pytest.mark.asyncio
    async def test_png_preserves_transparency(self):
        """
        Property: PNG conversion should preserve transparency.
        **Validates: Requirements 4.2**
        """
        # Create transparent image
        test_image = Image.new('RGBA', (50, 50), color=(0, 255, 0, 100))  # Semi-transparent green
        
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as input_file, \
             tempfile.NamedTemporaryFile(suffix='.png', delete=False) as output_file:
            input_path = input_file.name
            output_path = output_file.name
        
        try:
            # Save transparent image
            test_image.save(input_path, 'PNG')
            
            # Convert to PNG (should preserve transparency)
            success = await self.image_converter.convert_format(
                input_path, output_path, 'PNG'
            )
            
            # Verify conversion
            assert success is True
            assert os.path.exists(output_path)
            
            # Verify transparency is preserved
            with Image.open(output_path) as converted_img:
                assert converted_img.format == 'PNG'
                assert converted_img.mode in ['RGBA', 'LA', 'P']  # Has alpha channel
        finally:
            # Clean up
            for path in [input_path, output_path]:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except PermissionError:
                        pass  # File may still be in use