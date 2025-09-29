# config.py - Configuration settings
"""
Configuration file for PDF processing system.
Contains all API keys, rate limits, and system parameters.
"""

class Config:
    """Configuration class for PDF processor."""
    
    # API Keys
    GEMINI_APIS = [
        "AIzaSyAaW9YW6TOfMyCtT-eT9oFxsDjT8nrvGSg",
        "AIzaSyAUASTf4DiZc8cnkzBYosA5_9PMG5lag3Y", 
        "AIzaSyB2MY5vZRPrqNzfTtCAC4Y7P11CZrrKMKk",
        "AIzaSyBkLfzoGnoiCo2ji12hrQW7dnu7s1jjD5E"
    ]
    
    SCRAPING_APIS = [
        "68d9946b9c4ca00ca9a5b3c9",
        "68d994d7daf15e7be09ca49d", 
        "68d99514ad971ceb38fcf1a1",
        "68d99545f5dda498e89aeecf"
    ]
    
    # Processing Settings
    OUTPUT_DIR = "outputs"
    MODEL_NAME = "gemini-2.0-flash"
    MAX_WORKERS = 2
    
    # Rate Limiting
    REQUESTS_PER_MINUTE_LIMIT = 14
    DELAY_BETWEEN_REQUESTS = 5
    MAX_RETRIES = 3
    
    # Image Search Settings
    IMAGE_SEARCH_NUM_RESULTS = 5
    IMAGE_SEARCH_RETRIES = 3
    IMAGE_SEARCH_DELAY = 2
    
    # PDF Processing
    PDF_DPI = 200
    START_PAGE = 2  # Start from page 2
    
    # Logging
    LOG_DIR = "logs"
    LOG_LEVEL = "INFO"