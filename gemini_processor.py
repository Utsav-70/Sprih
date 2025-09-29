# gemini_processor.py - Gemini API processing module
"""
Gemini API processing module.
Handles content generation and retry logic.
"""

import json
import time
import random
import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted
from typing import Dict, Optional, Any
import re


class GeminiProcessor:
    """Process pages using Gemini API with retry logic."""
    
    # JSON Prompt Template
    PROMPT_TEMPLATE = """
You are an expert medical educator and summarizer. You will receive one handwritten notes page (as an image).
Your task is to extract meaning from the visual page, then produce structured outputs for learning and research.

Return the result strictly in the following JSON structure, nothing else:

{
  "page_number": <PAGE_NUMBER>,
  "summary": "A concise 50–100 word summary highlighting the main concepts, processes, and definitions on the page.",
  "flashcards": [
    {
      "question": "First key question derived from the page",
      "answer": "Clear and correct answer"
    },
    {
      "question": "Second key question",
      "answer": "Answer"
    },
    {
      "question": "Third key question",
      "answer": "Answer"
    },
    {
      "question": "Fourth key question",
      "answer": "Answer"
    },
    {
      "question": "Fifth key question",
      "answer": "Answer"
    }
  ],
  "search_query": "One 7–12 word descriptive search query that would retrieve educational images for this page"
}

Rules:
- Summary must be academic, not casual.
- Flashcards must test understanding of key medical facts, not trivial details.
- The search query must be specific but broad enough to get useful results.
"""
    
    def __init__(self, model_name="gemini-2.0-flash", max_retries=3, logger=None):
        """
        Initialize Gemini processor.
        
        Args:
            model_name: Name of the Gemini model to use
            max_retries: Maximum number of retry attempts
            logger: Logger instance
        """
        self.model_name = model_name
        self.max_retries = max_retries
        self.logger = logger
    
    def process_page(self, page_id: int, img: Any, api_key: str) -> Optional[Dict]:
        """
        Process a single page with retry logic.
        
        Args:
            page_id: Page number
            img: PIL Image object
            api_key: Gemini API key
            
        Returns:
            Dictionary with processed data or None if failed
        """
        for attempt in range(self.max_retries):
            try:
                return self._process_page_single_attempt(page_id, img, api_key)
            except ResourceExhausted as e:
                if self.logger:
                    self.logger.error(
                        f"Rate limit hit for page {page_id} "
                        f"on attempt {attempt + 1}: {str(e)}"
                    )
                
                # Extract retry delay from error message
                retry_delay = self._extract_retry_delay(str(e))
                
                if attempt < self.max_retries - 1:
                    # Add jitter to avoid thundering herd
                    jitter = random.uniform(0.1, 0.5) * retry_delay
                    total_delay = retry_delay + jitter
                    
                    if self.logger:
                        self.logger.warning(
                            f"Retrying page {page_id} in {total_delay:.1f}s "
                            f"(attempt {attempt + 1}/{self.max_retries})"
                        )
                    time.sleep(total_delay)
                else:
                    if self.logger:
                        self.logger.error(
                            f"All retries exhausted for page {page_id}"
                        )
                    raise
                    
            except Exception as e:
                if self.logger:
                    self.logger.error(
                        f"Non-rate-limit error for page {page_id}: {e}"
                    )
                
                if attempt < self.max_retries - 1:
                    if self.logger:
                        self.logger.info(
                            f"Retrying page {page_id} after general error "
                            f"(attempt {attempt + 1}/{self.max_retries})"
                        )
                    time.sleep(5)
                else:
                    raise
        
        return None
    
    def _process_page_single_attempt(self, page_id: int, img: Any, 
                                     api_key: str) -> Dict:
        """
        Process a single page (single attempt).
        
        Args:
            page_id: Page number
            img: PIL Image object
            api_key: Gemini API key
            
        Returns:
            Dictionary with processed data
        """
        if self.logger:
            self.logger.info(
                f"Starting Gemini processing for page {page_id}"
            )
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(self.model_name)
        
        # Generate content
        if self.logger:
            self.logger.debug(f"Sending request to Gemini for page {page_id}")
        
        start_time = time.time()
        response = model.generate_content(
            [self.PROMPT_TEMPLATE.replace("<PAGE_NUMBER>", str(page_id)), img],
            generation_config={"response_mime_type": "application/json"}
        )
        
        gemini_time = time.time() - start_time
        if self.logger:
            self.logger.info(
                f"Gemini API call for page {page_id} completed in {gemini_time:.2f}s"
            )
        
        # Parse JSON response
        try:
            data = json.loads(response.text)
            if self.logger:
                self.logger.debug(
                    f"Successfully parsed Gemini response for page {page_id}"
                )
        except Exception as e:
            if self.logger:
                self.logger.error(
                    f"JSON parsing failed for page {page_id}: {e}"
                )
                self.logger.warning(
                    f"Retrying page {page_id} after JSON parsing error"
                )
            time.sleep(10)
            return self._process_page_single_attempt(page_id, img, api_key)
        
        return data
    
    def _extract_retry_delay(self, error_message: str) -> float:
        """
        Extract retry delay from error message.
        
        Args:
            error_message: Error message string
            
        Returns:
            Retry delay in seconds (default 60)
        """
        try:
            if "retry in" in error_message.lower():
                delay_match = re.search(r'retry in (\d+\.?\d*)s', 
                                       error_message.lower())
                if delay_match:
                    return float(delay_match.group(1))
        except:
            pass
        
        return 60.0  # Default fallback