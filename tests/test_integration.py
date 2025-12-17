"""
Integration tests for end-to-end workflows.
**Feature: telegram-file-converter-bot**
"""

import pytest
import tempfile
import os
import asyncio
import time
from PIL import Image
from converters.image_converter import image_converter
from converters.pdf_converter import pdf_converter
from utils.file_utils import file_manager

def safe_cleanup(path):
    """Safely cleanup file with retry for Windows."""
    if os.path.exists(path):
        for _ in range(3):
            try:
                os.unlink(path)
                return
            except PermissionError:
                time.sleep(0.1)
            except:
                return

class TestEndToEndWorkflows:
    """Test complete file conversion workflows."""
    
    @pytest.mark.asyncio
    async def test_image_to_pdf_workflow(self):
        """
        Test complete image to PDF conversion workflow.
        **Validates: Requirements 4.1**
        """
        # Create test image
        test_image = Image.new('RGB', (200, 200), color='red')
        
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as input_file, \
             tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as output_file:
            
            try:
                # Save test image
                test_image.save(input_file.name, 'PNG')
                
                # Convert to PDF
                success = await image_converter.convert_to_pdf(
                    input_file.name, output_file.name
                )
                
                # Verify workflow
                assert success is True
                assert os.path.exists(output_file.name)
                assert os.path.getsize(output_file.name) > 0
                
                # Verify PDF is valid
                with open(output_file.name, 'rb') as f:
                    assert f.read(4) == b'%PDF'
                
            finally:
                # Cleanup
                safe_cleanup(input_file.name)
                safe_cleanup(output_file.name)
    
    @pytest.mark.asyncio
    async def test_image_format_conversion_workflow(self):
        """
        Test complete image format conversion workflow.
        **Validates: Requirements 4.2**
        """
        # Create test image
        test_image = Image.new('RGB', (100, 100), color='blue')
        
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as input_file, \
             tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as output_file:
            input_path = input_file.name
            output_path = output_file.name
        
        try:
            # Save test image
            test_image.save(input_path, 'PNG')
            
            # Convert format
            success = await image_converter.convert_format(
                input_path, output_path, 'JPEG'
            )
            
            # Verify workflow
            assert success is True
            assert os.path.exists(output_path)
            
            # Verify output format
            with Image.open(output_path) as converted:
                assert converted.format == 'JPEG'
        finally:
            # Cleanup
            for path in [input_path, output_path]:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except PermissionError:
                        pass  # File may still be in use
    
    @pytest.mark.asyncio
    async def test_file_manager_workflow(self):
        """
        Test complete file manager workflow.
        **Validates: Requirements 1.1, 7.1, 7.2**
        """
        # Create temp directory
        temp_dir = file_manager.create_temp_dir()
        
        try:
            # Verify directory exists
            assert os.path.exists(temp_dir)
            
            # Create test file in temp directory
            test_file = os.path.join(temp_dir, 'test.txt')
            with open(test_file, 'w') as f:
                f.write('test content')
            
            # Verify file exists
            assert os.path.exists(test_file)
            
            # Cleanup
            file_manager.cleanup_temp_dir(temp_dir)
            
            # Verify cleanup
            assert not os.path.exists(temp_dir)
            
        except Exception as e:
            # Ensure cleanup even on error
            if os.path.exists(temp_dir):
                file_manager.cleanup_temp_dir(temp_dir)
            raise e
    
    @pytest.mark.asyncio
    async def test_error_handling_workflow(self):
        """
        Test error handling in conversion workflows.
        **Validates: Requirements 4.5**
        """
        # Try to convert non-existent file
        success = await image_converter.convert_to_pdf(
            '/nonexistent/file.png',
            '/tmp/output.pdf'
        )
        
        # Should fail gracefully
        assert success is False
    
    @pytest.mark.asyncio
    async def test_concurrent_conversions(self):
        """
        Test concurrent conversion handling.
        **Validates: Requirements 8.2**
        """
        # Create multiple test images
        test_images = []
        for i in range(3):
            img = Image.new('RGB', (50, 50), color=(i*80, 0, 0))
            temp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
            temp_path = temp_file.name
            temp_file.close()  # Close file before saving
            img.save(temp_path, 'PNG')
            test_images.append(temp_path)
        
        output_files = []
        try:
            # Convert all images concurrently
            tasks = []
            
            for input_path in test_images:
                output_path = input_path.replace('.png', '.pdf')
                output_files.append(output_path)
                task = image_converter.convert_to_pdf(input_path, output_path)
                tasks.append(task)
            
            # Wait for all conversions
            results = await asyncio.gather(*tasks)
            
            # Verify all succeeded
            assert all(results)
            assert all(os.path.exists(f) for f in output_files)
        finally:
            # Cleanup
            for path in test_images + output_files:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except PermissionError:
                        pass  # File may still be in use