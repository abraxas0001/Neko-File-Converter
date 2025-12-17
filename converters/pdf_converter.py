"""
PDF converter for the Telegram File Converter Bot.
Handles PDF conversion using pdf2image and img2pdf.
"""

import os
import logging
from typing import List, Optional, Callable
from PIL import Image
import img2pdf
from pdf2image import convert_from_path

logger = logging.getLogger(__name__)

class PDFConverter:
    """Handles PDF conversion operations."""
    
    def __init__(self):
        """Initialize PDF converter."""
        pass
    
    async def pdf_to_images(
        self,
        input_path: str,
        output_dir: str,
        progress_callback: Optional[Callable] = None
    ) -> List[str]:
        """
        Convert PDF pages to individual image files.
        
        Args:
            input_path: Path to input PDF file
            output_dir: Directory for output image files
            progress_callback: Optional callback for progress updates
            
        Returns:
            List of output image file paths
        """
        try:
            if progress_callback:
                await progress_callback(0, "Starting PDF to images conversion...")
            
            # Convert PDF to images
            images = convert_from_path(input_path)
            
            if progress_callback:
                await progress_callback(25, f"Extracted {len(images)} pages from PDF...")
            
            output_files = []
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            
            for i, image in enumerate(images, 1):
                # Create numbered filename
                output_filename = f"{base_name}_page_{i:03d}.png"
                output_path = os.path.join(output_dir, output_filename)
                
                # Save image
                image.save(output_path, 'PNG')
                output_files.append(output_path)
                
                # Update progress
                if progress_callback:
                    progress = 25 + (i / len(images)) * 70
                    await progress_callback(progress, f"Saved page {i}/{len(images)}")
            
            if progress_callback:
                await progress_callback(100, f"PDF to images conversion completed! {len(output_files)} files created.")
            
            logger.info(f"Successfully converted PDF to {len(output_files)} images")
            return output_files
            
        except Exception as e:
            logger.error(f"PDF to images conversion failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Conversion failed: {str(e)}")
            return []
    
    async def images_to_pdf(
        self,
        image_paths: List[str],
        output_path: str,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Merge multiple images into a single PDF.
        
        Args:
            image_paths: List of paths to input image files
            output_path: Path for output PDF file
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if conversion successful, False otherwise
        """
        try:
            if progress_callback:
                await progress_callback(0, f"Starting merge of {len(image_paths)} images to PDF...")
            
            if not image_paths:
                raise ValueError("No image files provided")
            
            # Verify all images exist
            valid_images = []
            for i, img_path in enumerate(image_paths):
                if os.path.exists(img_path):
                    valid_images.append(img_path)
                    if progress_callback:
                        progress = (i / len(image_paths)) * 30
                        await progress_callback(progress, f"Validating image {i+1}/{len(image_paths)}")
                else:
                    logger.warning(f"Image file not found: {img_path}")
            
            if not valid_images:
                raise ValueError("No valid image files found")
            
            if progress_callback:
                await progress_callback(40, f"Merging {len(valid_images)} images...")
            
            # Convert images to PDF using img2pdf
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(valid_images))
            
            if progress_callback:
                await progress_callback(100, "Images to PDF conversion completed!")
            
            logger.info(f"Successfully merged {len(valid_images)} images to PDF: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Images to PDF conversion failed: {e}")
            if progress_callback:
                await progress_callback(0, f"Conversion failed: {str(e)}")
            return False
    
    async def check_password_protected(self, pdf_path: str) -> bool:
        """
        Check if PDF is password protected.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            True if password protected, False otherwise
        """
        try:
            # Try to convert first page - will fail if password protected
            convert_from_path(pdf_path, first_page=1, last_page=1)
            return False
        except Exception as e:
            error_msg = str(e).lower()
            if 'password' in error_msg or 'encrypted' in error_msg:
                return True
            # Re-raise if it's a different error
            raise e

# Global PDF converter instance
pdf_converter = PDFConverter()