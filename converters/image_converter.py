"""
Image converter for the Telegram File Converter Bot.
Handles image conversion using Pillow and img2pdf.
"""

import os
import logging
from typing import Optional, Callable
from PIL import Image
import img2pdf

logger = logging.getLogger(__name__)

class ImageConverter:
    """Handles image conversion operations."""
    
    def __init__(self):
        """Initialize image converter."""
        pass
    
    async def convert_to_pdf(
        self,
        input_path: str,
        output_path: str,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Convert image to PDF.
        
        Args:
            input_path: Path to input image file
            output_path: Path for output PDF file
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if conversion successful, False otherwise
        """
        try:
            if progress_callback:
                await progress_callback(0, "Starting image to PDF conversion...")
            
            # Convert image to PDF using img2pdf
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(input_path))
            
            if progress_callback:
                await progress_callback(100, "Image to PDF conversion completed!")
            
            logger.info(f"Successfully converted {input_path} to PDF: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Image to PDF conversion failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Conversion failed: {str(e)}")
            return False
    
    async def convert_format(
        self,
        input_path: str,
        output_path: str,
        target_format: str,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Convert image between formats (PNG, JPG, WebP).
        
        Args:
            input_path: Path to input image file
            output_path: Path for output image file
            target_format: Target format ('PNG', 'JPEG', 'WebP')
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if conversion successful, False otherwise
        """
        try:
            if progress_callback:
                await progress_callback(0, f"Starting conversion to {target_format}...")
            
            # Open image with Pillow
            with Image.open(input_path) as img:
                # Handle transparency for JPEG
                if target_format.upper() == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
                    # Create white background
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background
                
                # Convert and save
                if target_format.upper() == 'JPEG':
                    img.save(output_path, 'JPEG', quality=95, optimize=True)
                elif target_format.upper() == 'PNG':
                    img.save(output_path, 'PNG', optimize=True)
                elif target_format.upper() == 'WEBP':
                    img.save(output_path, 'WebP', quality=95, optimize=True)
                else:
                    raise ValueError(f"Unsupported format: {target_format}")
            
            if progress_callback:
                await progress_callback(100, f"Conversion to {target_format} completed!")
            
            logger.info(f"Successfully converted {input_path} to {target_format}: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Image format conversion failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Conversion failed: {str(e)}")
            return False

# Global image converter instance
image_converter = ImageConverter()