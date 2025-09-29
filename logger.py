# logger.py - Logging configuration module
"""
Logging module for PDF processing system.
Sets up comprehensive logging with multiple handlers and loggers.
"""

import logging
from pathlib import Path
from datetime import datetime


class LoggerSetup:
    """Setup and manage logging for the PDF processor."""
    
    def __init__(self, log_dir="logs", log_level="INFO"):
        """Initialize logger setup."""
        self.log_dir = Path(log_dir)
        self.log_level = getattr(logging, log_level.upper())
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create logs directory
        self.log_dir.mkdir(exist_ok=True)
        
        # Initialize loggers
        self.main_logger = None
        self.api_logger = None
        self.gemini_logger = None
        self.scraping_logger = None
        
    def setup(self):
        """Setup all loggers and handlers."""
        log_format = "%(asctime)s - %(name)s - %(levelname)s - [%(threadName)s] - %(message)s"
        
        # Setup root logger
        logging.basicConfig(
            level=self.log_level,
            format=log_format,
            handlers=[
                logging.FileHandler(
                    self.log_dir / f"pdf_processor_{self.timestamp}.log",
                    encoding='utf-8'
                ),
                logging.StreamHandler()
            ]
        )
        
        # Create specialized loggers
        self.main_logger = logging.getLogger("PDFProcessor")
        self.api_logger = logging.getLogger("APIManager")
        self.gemini_logger = logging.getLogger("GeminiAPI")
        self.scraping_logger = logging.getLogger("ScrapingAPI")
        
        # Create separate file handlers
        api_handler = logging.FileHandler(
            self.log_dir / f"api_calls_{self.timestamp}.log",
            encoding='utf-8'
        )
        error_handler = logging.FileHandler(
            self.log_dir / f"errors_{self.timestamp}.log",
            encoding='utf-8'
        )
        
        api_handler.setFormatter(logging.Formatter(log_format))
        error_handler.setFormatter(logging.Formatter(log_format))
        error_handler.setLevel(logging.ERROR)
        
        # Add handlers to loggers
        self.api_logger.addHandler(api_handler)
        self.gemini_logger.addHandler(api_handler)
        self.scraping_logger.addHandler(api_handler)
        
        # Add error handlers to all loggers
        for logger in [self.main_logger, self.api_logger, 
                      self.gemini_logger, self.scraping_logger]:
            logger.addHandler(error_handler)
        
        # Log session start
        self.main_logger.info("=" * 60)
        self.main_logger.info("PDF Processing Session Started")
        self.main_logger.info("=" * 60)
        
        return self
    
    def get_loggers(self):
        """Return all loggers as a tuple."""
        return (self.main_logger, self.api_logger, 
                self.gemini_logger, self.scraping_logger)
    
    def close(self):
        """Close all log handlers."""
        for handler in logging.getLogger().handlers[:]:
            handler.close()
            logging.getLogger().removeHandler(handler)