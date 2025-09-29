#!/usr/bin/env python3
# main.py - Main application script
"""
Main application script for parallel PDF processing.
Orchestrates all modules to process PDF files.
"""

import time
from pathlib import Path

# Import all modules (assumes they're in the same directory or installed)
try:
    from config import Config
    from logger import LoggerSetup
    from rate_limiter import RateLimiter
    from image_search import ImageSearcher
    from gemini_processor import GeminiProcessor
    from pdf_processor import PDFProcessor
    from result_manager import ResultManager
    from page_worker import PageWorker
    from parallel_processor import ParallelProcessor
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Make sure all module files are in the same directory as main.py")
    exit(1)


class PDFProcessingApp:
    """Main application class for PDF processing."""
    
    def __init__(self, config=None):
        """
        Initialize the application.
        
        Args:
            config: Configuration object (uses Config() if None)
        """
        self.config = config or Config()
        
        # Initialize logger
        logger_setup = LoggerSetup(
            log_dir=self.config.LOG_DIR,
            log_level=self.config.LOG_LEVEL
        ).setup()
        
        self.main_logger, self.api_logger, \
        self.gemini_logger, self.scraping_logger = logger_setup.get_loggers()
        
        # Initialize components
        self._initialize_components()
        
    def _initialize_components(self):
        """Initialize all processing components."""
        self.main_logger.info("Initializing processing components")
        
        # Rate limiter
        self.rate_limiter = RateLimiter(
            num_apis=len(self.config.GEMINI_APIS),
            requests_per_minute=self.config.REQUESTS_PER_MINUTE_LIMIT,
            delay_between_requests=self.config.DELAY_BETWEEN_REQUESTS,
            logger=self.api_logger
        )
        
        # Image searcher
        self.image_searcher = ImageSearcher(
            num_results=self.config.IMAGE_SEARCH_NUM_RESULTS,
            retries=self.config.IMAGE_SEARCH_RETRIES,
            delay=self.config.IMAGE_SEARCH_DELAY,
            logger=self.scraping_logger
        )
        
        # Gemini processor
        self.gemini_processor = GeminiProcessor(
            model_name=self.config.MODEL_NAME,
            max_retries=self.config.MAX_RETRIES,
            logger=self.gemini_logger
        )
        
        # PDF processor
        self.pdf_processor = PDFProcessor(
            dpi=self.config.PDF_DPI,
            start_page=self.config.START_PAGE,
            logger=self.main_logger
        )
        
        # Result manager
        self.result_manager = ResultManager(
            output_dir=self.config.OUTPUT_DIR,
            logger=self.main_logger
        )
        
        # Page worker
        self.page_worker = PageWorker(
            gemini_processor=self.gemini_processor,
            image_searcher=self.image_searcher,
            rate_limiter=self.rate_limiter,
            gemini_apis=self.config.GEMINI_APIS,
            scraping_apis=self.config.SCRAPING_APIS,
            logger=self.main_logger
        )
        
        # Parallel processor
        self.parallel_processor = ParallelProcessor(
            page_worker=self.page_worker,
            result_manager=self.result_manager,
            max_workers=self.config.MAX_WORKERS,
            logger=self.main_logger
        )
        
        self.main_logger.info("All components initialized successfully")
    
    def process_pdf(self, pdf_path: str):
        """
        Process a PDF file.
        
        Args:
            pdf_path: Path to PDF file
        """
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            self.main_logger.error(f"PDF file not found: {pdf_path}")
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        self.main_logger.info("="*60)
        self.main_logger.info("STARTING PDF PROCESSING")
        self.main_logger.info("="*60)
        self.main_logger.info(f"Input PDF: {pdf_path}")
        self.main_logger.info(f"Output directory: {self.config.OUTPUT_DIR}")
        self.main_logger.info(f"Max workers: {self.config.MAX_WORKERS}")
        self.main_logger.info(
            f"Rate limit per API: {self.config.REQUESTS_PER_MINUTE_LIMIT} "
            f"requests/minute"
        )
        self.main_logger.info(
            f"Delay between requests: {self.config.DELAY_BETWEEN_REQUESTS}s"
        )
        
        # Convert PDF to images
        images = self.pdf_processor.pdf_to_images(pdf_path)
        
        # Prepare page data
        page_data = self.pdf_processor.prepare_page_data(images)
        
        # Process all pages in parallel
        completed, failed, processing_time = \
            self.parallel_processor.process_all_pages(page_data)
        
        # Save results
        self.result_manager.save_all()
        
        # Get statistics
        stats = self.result_manager.get_stats()
        
        # Print and log API usage statistics
        self.main_logger.info("API Usage Statistics:")
        print("\n📊 API Usage Statistics:")
        
        usage_stats = self.rate_limiter.get_usage_stats()
        for i, count in usage_stats.items():
            usage_msg = f"API Set {i + 1}: {count} requests"
            self.main_logger.info(usage_msg)
            print(f"  {usage_msg}")
        
        # Final summary
        success_rate = (completed / len(page_data)) * 100 if page_data else 0
        
        self.main_logger.info("="*60)
        self.main_logger.info("PROCESSING SUMMARY")
        self.main_logger.info("="*60)
        self.main_logger.info(f"Successfully processed: {completed}/{len(page_data)} pages")
        self.main_logger.info(f"Failed: {failed}/{len(page_data)} pages")
        self.main_logger.info(f"Success rate: {success_rate:.1f}%")
        self.main_logger.info(f"Total flashcards generated: {stats['total_flashcards']}")
        self.main_logger.info(f"Total images found: {stats['total_images']}")
        self.main_logger.info(f"Total processing time: {processing_time:.2f} seconds")
        self.main_logger.info(
            f"Average time per page: {processing_time/len(page_data):.2f} seconds"
        )
        self.main_logger.info("="*60)
        
        print(f"\n🎉 Processing complete!")
        print(f"📊 {completed}/{len(page_data)} pages processed ({success_rate:.1f}% success)")
        print(f"📝 Generated {stats['total_flashcards']} flashcards")
        print(f"🖼️  Found {stats['total_images']} images")
        print(f"⏱️  Total time: {processing_time:.2f} seconds")
        
        if failed > 0:
            self.main_logger.warning(
                f"Some pages failed to process. Check error logs for details."
            )
            print(f"⚠️ Warning: {failed} pages failed. Check logs for details.")
        
        print(f"📁 Check the 'logs' directory for detailed processing logs")
        
        return {
            "completed": completed,
            "failed": failed,
            "processing_time": processing_time,
            "stats": stats
        }


def main():
    """Main entry point."""
    # Configuration
    INPUT_PDF = "Sprih_doc.pdf"  
    
    try:
        # Create and run application
        app = PDFProcessingApp()
        
        start_time = time.time()
        results = app.process_pdf(INPUT_PDF)
        total_time = time.time() - start_time
        
        print(f"\n⏱️  Total session time: {total_time:.2f} seconds")
        print(f"✅ Session completed successfully")
        
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print(f"Please check that the PDF file exists and the path is correct")
        return 1
        
    except Exception as e:
        print(f"💥 Critical error: {e}")
        print(f"📁 Check the 'logs' directory for detailed error information")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        # Clean up logging
        import logging
        for handler in logging.getLogger().handlers[:]:
            handler.close()
            logging.getLogger().removeHandler(handler)
    
    return 0


if __name__ == "__main__":
    exit(main())