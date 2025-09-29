# parallel_processor.py - Parallel processing orchestrator
"""
Parallel processing orchestrator module.
Coordinates parallel page processing using thread pool.
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple, Any


class ParallelProcessor:
    """Orchestrate parallel processing of PDF pages."""
    
    def __init__(self, page_worker, result_manager, 
                 max_workers=2, logger=None):
        """
        Initialize parallel processor.
        
        Args:
            page_worker: PageWorker instance
            result_manager: ResultManager instance
            max_workers: Maximum number of parallel workers
            logger: Logger instance
        """
        self.page_worker = page_worker
        self.result_manager = result_manager
        self.max_workers = max_workers
        self.logger = logger
    
    def process_all_pages(self, page_data: List[Tuple[int, Any]]) -> Tuple[int, int, float]:
        """
        Process all pages in parallel.
        
        Args:
            page_data: List of (page_id, image) tuples
            
        Returns:
            Tuple of (completed_count, failed_count, processing_time)
        """
        if self.logger:
            self.logger.info("="*50)
            self.logger.info("STARTING PARALLEL PROCESSING")
            self.logger.info("="*50)
            self.logger.info(f"Total pages to process: {len(page_data)}")
            self.logger.info(f"Max workers: {self.max_workers}")
        
        completed_count = 0
        failed_count = 0
        processing_start_time = time.time()
        
        # Process pages in parallel
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            if self.logger:
                self.logger.info("Submitting all tasks to thread pool")
            
            future_to_page = {
                executor.submit(self.page_worker.process_page, data): data[0] 
                for data in page_data
            }
            
            if self.logger:
                self.logger.info(f"Submitted {len(future_to_page)} tasks")
            
            # Collect results as they complete
            for future in as_completed(future_to_page):
                page_id = future_to_page[future]
                try:
                    result = future.result()
                    if result:
                        self.result_manager.add_result(result)
                        completed_count += 1
                        
                        if self.logger:
                            self.logger.info(
                                f"Collected results for page {result['page_id']} "
                                f"({completed_count}/{len(page_data)} completed)"
                            )
                        print(
                            f"📥 Collected results for page {result['page_id']} "
                            f"({completed_count}/{len(page_data)} completed)"
                        )
                    else:
                        failed_count += 1
                        if self.logger:
                            self.logger.error(
                                f"Failed to process page {page_id} "
                                f"({failed_count} failures so far)"
                            )
                        print(f"❌ Failed to process page {page_id}")
                        
                except Exception as e:
                    failed_count += 1
                    if self.logger:
                        self.logger.error(
                            f"Exception for page {page_id}: {str(e)}",
                            exc_info=True
                        )
                    print(f"❌ Exception for page {page_id}: {str(e)}")
        
        processing_time = time.time() - processing_start_time
        
        if self.logger:
            self.logger.info(f"Parallel processing completed in {processing_time:.2f}s")
            self.logger.info(
                f"Successfully processed: {completed_count}/{len(page_data)} pages"
            )
            self.logger.info(f"Failed: {failed_count}/{len(page_data)} pages")
        
        return completed_count, failed_count, processing_time