# rate_limiter.py - Rate limiting module
"""
Rate limiting module for API calls.
Manages request throttling and API selection.
"""

import time
import threading
from typing import Tuple
import sys


class RateLimiter:
    """Manage rate limiting for multiple API keys."""
    
    def __init__(self, num_apis, requests_per_minute=14, 
                 delay_between_requests=5, logger=None):
        """
        Initialize rate limiter.
        
        Args:
            num_apis: Number of API keys to manage
            requests_per_minute: Maximum requests per minute per API
            delay_between_requests: Minimum seconds between requests
            logger: Logger instance for logging
        """
        self.num_apis = num_apis
        self.requests_per_minute = requests_per_minute
        self.delay_between_requests = delay_between_requests
        self.logger = logger
        
        # Tracking dictionaries
        self.api_usage_count = {i: 0 for i in range(num_apis)}
        self.api_last_request_time = {i: 0 for i in range(num_apis)}
        self.api_request_times = {i: [] for i in range(num_apis)}
        
        # Thread safety
        self.lock = threading.Lock()
        self.rate_limit_lock = threading.Lock()
    
    def wait_for_rate_limit(self, api_index):
        """
        Ensure we don't exceed rate limits for a specific API.
        
        Args:
            api_index: Index of the API to check
        """
        thread_name = threading.current_thread().name
        print(f"[DEBUG-1] {thread_name} entering wait_for_rate_limit for API {api_index + 1}", 
              file=sys.stderr, flush=True)
        
        iteration = 0
        while True:
            iteration += 1
            print(f"[DEBUG-2] {thread_name} iteration {iteration} for API {api_index + 1}", 
                  file=sys.stderr, flush=True)
            
            print(f"[DEBUG-3] {thread_name} attempting to acquire rate_limit_lock", 
                  file=sys.stderr, flush=True)
            
            with self.rate_limit_lock:
                print(f"[DEBUG-4] {thread_name} acquired rate_limit_lock", 
                      file=sys.stderr, flush=True)
                
                current_time = time.time()
                
                # Clean old request times (older than 60 seconds)
                old_count = len(self.api_request_times[api_index])
                self.api_request_times[api_index] = [
                    req_time for req_time in self.api_request_times[api_index] 
                    if current_time - req_time < 60
                ]
                new_count = len(self.api_request_times[api_index])
                print(f"[DEBUG-5] {thread_name} cleaned requests: {old_count} -> {new_count}", 
                      file=sys.stderr, flush=True)
                
                wait_time = 0  # Initialize wait_time
                
                # Check if we're at the rate limit
                if len(self.api_request_times[api_index]) >= self.requests_per_minute:
                    oldest_request = min(self.api_request_times[api_index])
                    wait_time = 60 - (current_time - oldest_request) + 1
                    
                    print(f"[DEBUG-6] {thread_name} rate limit hit, wait_time={wait_time:.1f}s", 
                          file=sys.stderr, flush=True)
                    
                    if wait_time > 0:
                        if self.logger:
                            self.logger.warning(
                                f"Rate limit reached for API {api_index + 1}. "
                                f"Waiting {wait_time:.1f}s"
                            )
                else:
                    # Check minimum delay between requests
                    last_request = self.api_last_request_time[api_index]
                    time_since_last = current_time - last_request
                    
                    print(f"[DEBUG-7] {thread_name} time_since_last={time_since_last:.1f}s", 
                          file=sys.stderr, flush=True)
                    
                    if time_since_last < self.delay_between_requests:
                        wait_time = self.delay_between_requests - time_since_last
                        print(f"[DEBUG-8] {thread_name} enforcing delay, wait_time={wait_time:.1f}s", 
                              file=sys.stderr, flush=True)
                        if self.logger:
                            self.logger.debug(
                                f"Enforcing minimum delay for API {api_index + 1}: "
                                f"{wait_time:.1f}s"
                            )
                    else:
                        wait_time = 0
                    
                    if wait_time <= 0:
                        # Good to go - record this request time
                        print(f"[DEBUG-9] {thread_name} proceeding with request", 
                              file=sys.stderr, flush=True)
                        self.api_request_times[api_index].append(time.time())
                        self.api_last_request_time[api_index] = time.time()
                        print(f"[DEBUG-10] {thread_name} exiting wait_for_rate_limit successfully", 
                              file=sys.stderr, flush=True)
                        return  # Exit the loop
            
            print(f"[DEBUG-11] {thread_name} released rate_limit_lock", 
                  file=sys.stderr, flush=True)
            
            # Sleep outside the lock
            if wait_time > 0:
                print(f"[DEBUG-12] {thread_name} sleeping for {wait_time:.1f}s", 
                      file=sys.stderr, flush=True)
                time.sleep(wait_time)
                print(f"[DEBUG-13] {thread_name} woke up, will retry", 
                      file=sys.stderr, flush=True)
    
    def get_next_api_index(self) -> int:
        """
        Get the index of the least used API with intelligent selection.
        
        Returns:
            Index of the selected API
        """
        thread_name = threading.current_thread().name
        print(f"[DEBUG-API-1] {thread_name} entering get_next_api_index", 
              file=sys.stderr, flush=True)
        
        with self.lock:
            print(f"[DEBUG-API-2] {thread_name} acquired lock", 
                  file=sys.stderr, flush=True)
            
            best_api = None
            min_score = float('inf')
            
            current_time = time.time()
            for i, count in self.api_usage_count.items():
                # Calculate score based on usage count and recent activity
                recent_requests = len([
                    req_time for req_time in self.api_request_times[i] 
                    if current_time - req_time < 60
                ])
                last_request_time = self.api_last_request_time[i]
                time_since_last = current_time - last_request_time
                
                # Score: lower is better
                score = count * 10 + recent_requests * 5 - min(time_since_last, 30)
                
                if score < min_score:
                    min_score = score
                    best_api = i
            
            self.api_usage_count[best_api] += 1
            
            print(f"[DEBUG-API-3] {thread_name} selected API {best_api + 1}", 
                  file=sys.stderr, flush=True)
            
            if self.logger:
                self.logger.info(
                    f"Assigned API set {best_api + 1} "
                    f"(usage: {self.api_usage_count[best_api]}, "
                    f"recent: {len(self.api_request_times[best_api])})"
                )
            
            return best_api
    
    def get_usage_stats(self):
        """
        Get API usage statistics.
        
        Returns:
            Dictionary with usage statistics for each API
        """
        return dict(self.api_usage_count)