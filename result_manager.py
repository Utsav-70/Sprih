# result_manager.py - Result management module
"""
Result management module.
Handles result storage, sorting, and file operations.
"""

import json
import os
from pathlib import Path
from typing import Dict
import threading


class ResultManager:
    """Manage processing results and file operations."""
    
    def __init__(self, output_dir="outputs", logger=None):
        """
        Initialize result manager.
        
        Args:
            output_dir: Directory for output files
            logger: Logger instance
        """
        self.output_dir = Path(output_dir)
        self.logger = logger
        
        # Result storage
        self.summary_results = {}
        self.flashcard_results = {}
        self.search_results = {}
        self.image_urls = {}
        
        # Thread safety
        self.lock = threading.Lock()
        
        # Create output directory
        self.output_dir.mkdir(exist_ok=True)
    
    def add_result(self, result: Dict):
        """
        Add a processing result.
        
        Args:
            result: Dictionary with processing results
        """
        with self.lock:
            page_id = result["page_id"]
            self.summary_results[page_id] = result["summary"]
            self.flashcard_results[page_id] = result["flashcards"]
            self.search_results[page_id] = result["search_query"]
            self.image_urls[page_id] = result["image_urls"]
            
            if self.logger:
                self.logger.debug(f"Added results for page {page_id}")
    
    def sort_results(self):
        """Sort all results by page number."""
        if self.logger:
            self.logger.info("Sorting results by page number")
        
        self.summary_results = self._sort_dict(self.summary_results)
        self.flashcard_results = self._sort_dict(self.flashcard_results)
        self.search_results = self._sort_dict(self.search_results)
        self.image_urls = self._sort_dict(self.image_urls)
        
        if self.logger:
            self.logger.info(
                f"Sorted {len(self.summary_results)} pages in ascending order"
            )
    
    def _sort_dict(self, data_dict: Dict) -> Dict:
        """
        Sort dictionary by page number.
        
        Args:
            data_dict: Dictionary to sort
            
        Returns:
            Sorted dictionary
        """
        return dict(sorted(data_dict.items(), key=lambda item: int(item[0])))
    
    def save_all(self):
        """Save all results to JSON files."""
        if self.logger:
            self.logger.info("Saving results to files")
        
        # Sort before saving
        self.sort_results()
        
        # Define output files
        files = {
            "summary.json": self.summary_results,
            "flashcard.json": self.flashcard_results,
            "search.json": self.search_results,
            "image_urls.json": self.image_urls
        }
        
        # Save each file
        for filename, data in files.items():
            output_file = self.output_dir / filename
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            if self.logger:
                self.logger.info(f"Saved {filename} to {output_file}")
            print(f"✅ {filename} saved to {output_file}")
    
    def get_stats(self) -> Dict:
        """
        Get result statistics.
        
        Returns:
            Dictionary with statistics
        """
        return {
            "total_pages": len(self.summary_results),
            "total_flashcards": sum(
                len(cards) for cards in self.flashcard_results.values()
            ),
            "total_images": sum(
                len(urls) for urls in self.image_urls.values()
            )
        }