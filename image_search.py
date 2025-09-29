# image_search.py - Image search module
"""
Image search module using Scrapingdog API.
Handles image URL retrieval with retry logic.
"""

import requests
import json
import time
from typing import List, Optional


class ImageSearcher:
    """Handle image searches using Scrapingdog API."""
    
    def __init__(self, num_results=5, retries=3, delay=2, logger=None):
        """
        Initialize image searcher.
        
        Args:
            num_results: Number of image results to retrieve
            retries: Number of retry attempts
            delay: Delay between retries in seconds
            logger: Logger instance
        """
        self.num_results = num_results
        self.retries = retries
        self.delay = delay
        self.logger = logger
        self.base_url = "https://api.scrapingdog.com/google_images/"
    
    def search(self, query: str, api_key: str) -> List[str]:
        """
        Search for images using the Scrapingdog API.
        
        Args:
            query: Search query string
            api_key: Scrapingdog API key
            
        Returns:
            List of image URLs
        """
        if self.logger:
            self.logger.info(
                f"Starting image search for query: '{query}' "
                f"with {self.num_results} results"
            )
        
        params = {
            "api_key": api_key,
            "query": query,
            "num": self.num_results
        }
        
        for attempt in range(1, self.retries + 1):
            try:
                if self.logger:
                    self.logger.debug(
                        f"Attempt {attempt}/{self.retries} for query: '{query}'"
                    )
                
                response = requests.get(
                    self.base_url,
                    params=params,
                    timeout=15
                )
                
                if response.status_code != 200:
                    error_msg = (
                        f"HTTP {response.status_code} for query '{query}': "
                        f"{response.text[:200]}"
                    )
                    if self.logger:
                        self.logger.error(error_msg)
                    print(f"❌ Error {response.status_code} for query '{query}'")
                else:
                    try:
                        results = response.json()
                        if self.logger:
                            self.logger.debug(
                                f"Successfully parsed JSON for query: '{query}'"
                            )
                    except json.JSONDecodeError as e:
                        if self.logger:
                            self.logger.warning(
                                f"JSON decode error for query '{query}' "
                                f"(attempt {attempt}): {e}"
                            )
                        print(f"⚠️ JSON decode error for query '{query}' "
                              f"(attempt {attempt})")
                        time.sleep(self.delay)
                        continue
                    
                    # Extract valid image URLs
                    image_urls = self._extract_image_urls(results)
                    
                    if image_urls:
                        if self.logger:
                            self.logger.info(
                                f"Found {len(image_urls)} images for query: '{query}'"
                            )
                        return image_urls
                    else:
                        if self.logger:
                            self.logger.warning(
                                f"No valid images found for query '{query}' "
                                f"(attempt {attempt})"
                            )
                        print(f"⚠️ No valid images found for query '{query}' "
                              f"(attempt {attempt})")
                        
            except requests.RequestException as e:
                if self.logger:
                    self.logger.error(
                        f"Request error for query '{query}' (attempt {attempt}): {e}"
                    )
                print(f"⚠️ Request error for query '{query}' (attempt {attempt}): {e}")
            
            # Retry after delay
            if attempt < self.retries:
                if self.logger:
                    self.logger.debug(f"Waiting {self.delay}s before retry...")
                time.sleep(self.delay)
        
        # All retries failed
        if self.logger:
            self.logger.error(
                f"Failed to fetch images for query '{query}' "
                f"after {self.retries} retries"
            )
        print(f"🚨 Failed to fetch images for query '{query}' "
              f"after {self.retries} retries.")
        return []
    
    def _extract_image_urls(self, results: dict) -> List[str]:
        """
        Extract image URLs from API results.
        
        Args:
            results: API response dictionary
            
        Returns:
            List of image URLs
        """
        image_urls = []
        for item in results.get("images_results", []):
            if isinstance(item, dict) and "original" in item:
                image_urls.append(item["original"])
            if len(image_urls) >= self.num_results:
                break
        return image_urls