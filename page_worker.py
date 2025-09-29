# page_worker.py - Page processing worker module
"""
Page processing worker module.
Coordinates processing of individual pages.
"""

import time
from typing import Dict, Optional, Any, Tuple


class PageWorker:
    """Worker for processing individual pages."""
    
    def __init__(self, gemini_processor, image_searcher, 
                 rate_limiter, gemini_apis, scraping_apis, logger=None):
        """
        Initialize page worker.
        
        Args:
            gemini_processor: GeminiProcessor instance
            image_searcher: ImageSearcher instance
            rate_limiter: RateLimiter instance
            gemini_apis: List of Gemini API keys
            scraping_apis: List of Scraping API keys
            logger: Logger instance
        """
        self.gemini_processor = gemini_processor
        self.image_searcher = image_searcher
        self.rate_limiter = rate_limiter
        self.gemini_apis = gemini_apis
        self.scraping_apis = scraping_apis
        self.logger = logger
    
    def process_page(self, page_data: Tuple[int, Any]) -> Optional[Dict]:
        """
        Process a single page.
        
        Args:
            page_data: Tuple of (page_id, image)
            
        Returns:
            Dictionary with results or None if failed
        """
        page_id, img = page_data
        
        # Get API pair
        api_index = self.rate_limiter.get_next_api_index()
        gemini_api = self.gemini_apis[api_index]
        scraping_api = self.scraping_apis[api_index]
        
        if self.logger:
            self.logger.info(
                f"Starting processing for page {page_id} "
                f"with API set {api_index + 1}"
            )
        print(f"🔄 Processing page {page_id} with API set {api_index + 1}...")
        
        start_time = time.time()
        
        try:
            # Wait for rate limit
            self.rate_limiter.wait_for_rate_limit(api_index)
            
            # Process with Gemini
            gemini_start = time.time()
            data = self.gemini_processor.process_page(page_id, img, gemini_api)
            gemini_time = time.time() - gemini_start
            
            if not data:
                if self.logger:
                    self.logger.error(f"Gemini processing failed for page {page_id}")
                return None
            
            # Get search query
            search_query = data.get("search_query", "")
            if self.logger:
                self.logger.info(
                    f"Generated search query for page {page_id}: '{search_query}'"
                )
            
            # Search for images
            image_start = time.time()
            image_urls = self.image_searcher.search(search_query, scraping_api)
            image_time = time.time() - image_start
            
            # Prepare result
            result = {
                "page_id": page_id,
                "summary": data.get("summary", ""),
                "flashcards": data.get("flashcards", []),
                "search_query": search_query,
                "image_urls": image_urls
            }
            
            processing_time = time.time() - start_time
            
            if self.logger:
                self.logger.info(
                    f"Page {page_id} processed successfully in {processing_time:.2f}s "
                    f"(Gemini: {gemini_time:.2f}s, Images: {image_time:.2f}s)"
                )
            print(f"✅ Successfully processed page {page_id}")
            
            return result
            
        except Exception as e:
            processing_time = time.time() - start_time
            if self.logger:
                self.logger.error(
                    f"Page {page_id} processing failed with exception "
                    f"after {processing_time:.2f}s: {e}",
                    exc_info=True
                )
            print(f"❌ Error processing page {page_id}: {str(e)}")
            return None