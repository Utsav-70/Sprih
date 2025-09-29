# pdf_processor.py - PDF processing module
"""
PDF processing module.
Handles PDF to image conversion and page management.
"""

import pypdfium2 as pdfium
from pathlib import Path
from typing import List
from PIL import Image


class PDFProcessor:
    """Handle PDF processing and conversion."""
    
    def __init__(self, dpi=200, start_page=2, logger=None):
        """
        Initialize PDF processor.
        
        Args:
            dpi: Resolution for PDF rendering
            start_page: Starting page number (1-indexed)
            logger: Logger instance
        """
        self.dpi = dpi
        self.start_page = start_page
        self.logger = logger
    
    def pdf_to_images(self, pdf_path: str) -> List[Image.Image]:
        """
        Convert PDF pages to images.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of PIL Image objects
        """
        pdf_path = Path(pdf_path)
        
        if self.logger:
            self.logger.info(
                f"Converting PDF to images: {pdf_path} (DPI: {self.dpi})"
            )
        
        try:
            pdf = pdfium.PdfDocument(pdf_path)
            n_pages = len(pdf)
            images = []
            
            if self.logger:
                self.logger.info(f"PDF contains {n_pages} pages")
            
            for i in range(n_pages):
                if self.logger:
                    self.logger.debug(
                        f"Converting page {i + 1}/{n_pages} to image"
                    )
                
                page = pdf[i]
                bitmap = page.render(scale=self.dpi/72).to_pil()
                images.append(bitmap)
            
            if self.logger:
                self.logger.info(
                    f"Successfully converted {len(images)} pages to images"
                )
            
            return images
            
        except Exception as e:
            if self.logger:
                self.logger.error(
                    f"Error converting PDF to images: {e}",
                    exc_info=True
                )
            raise
    
    def prepare_page_data(self, images: List[Image.Image]) -> List[tuple]:
        """
        Prepare page data for processing.
        
        Args:
            images: List of PIL images
            
        Returns:
            List of (page_id, image) tuples
        """
        page_data = [
            (idx + self.start_page, img) 
            for idx, img in enumerate(images)
        ]
        
        if self.logger:
            self.logger.info(
                f"Prepared {len(page_data)} pages for processing "
                f"(starting from page {self.start_page})"
            )
        
        return page_data