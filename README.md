# PDF Medical Notes Processor

A modular, parallel PDF processing system that extracts summaries, generates flashcards, and retrieves educational images from handwritten medical notes using Google Gemini AI and Scrapingdog API.

## 🏗️ Architecture

The system is built with a modular architecture for maintainability and scalability:

```
├── config.py              # Configuration and settings
├── logger.py              # Logging system
├── rate_limiter.py        # API rate limiting
├── image_search.py        # Image search functionality
├── gemini_processor.py    # Gemini AI processing
├── pdf_processor.py       # PDF to image conversion
├── result_manager.py      # Result storage and management
├── page_worker.py         # Page processing worker
├── parallel_processor.py  # Parallel processing orchestrator
└── main.py                # Main application entry point
```

## ✨ Features

- **Parallel Processing**: Process multiple pages simultaneously using thread pools
- **Intelligent Rate Limiting**: Automatic API quota management across multiple keys
- **Robust Error Handling**: Automatic retries with exponential backoff
- **Comprehensive Logging**: Separate logs for different components and errors
- **Modular Design**: Easy to maintain, test, and extend
- **Smart API Selection**: Load balancing across multiple API keys
- **Sorted Output**: Results automatically sorted by page number

## 📋 Output

For each PDF page, the system generates:

1. **Summary**: 50-100 word academic summary
2. **Flashcards**: 5 Q&A pairs for study
3. **Search Query**: Educational image search query
4. **Image URLs**: 5 relevant educational images

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd pdf-processor

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Edit `config.py` to add your API keys:

```python
class Config:
    # Add your Gemini API keys
    GEMINI_APIS = [
        "your-gemini-key-1",
        "your-gemini-key-2",
        # ...
    ]
    
    # Add your Scrapingdog API keys
    SCRAPING_APIS = [
        "your-scraping-key-1",
        "your-scraping-key-2",
        # ...
    ]
```

### 3. Run

```bash
python main.py
```

## ⚙️ Configuration Options

In `config.py`, you can adjust:

| Setting | Description | Default |
|---------|-------------|---------|
| `MAX_WORKERS` | Number of parallel workers | 2 |
| `REQUESTS_PER_MINUTE_LIMIT` | API requests per minute | 14 |
| `DELAY_BETWEEN_REQUESTS` | Minimum delay between requests (seconds) | 5 |
| `MAX_RETRIES` | Maximum retry attempts | 3 |
| `PDF_DPI` | PDF rendering resolution | 200 |
| `START_PAGE` | Starting page number | 2 |

## 📊 Output Files

All results are saved in the `outputs/` directory:

- **`summary.json`** - Page summaries
- **`flashcard.json`** - Q&A flashcards
- **`search.json`** - Image search queries
- **`image_urls.json`** - Found image URLs

Example output structure:

```json
{
  "2": "Summary of page 2...",
  "3": "Summary of page 3...",
  "4": "Summary of page 4..."
}
```

## 📁 Logs

Detailed logs are stored in the `logs/` directory:

- **`pdf_processor_TIMESTAMP.log`** - Main processing log
- **`api_calls_TIMESTAMP.log`** - API call details
- **`errors_TIMESTAMP.log`** - Errors only

## 🔧 Customization

### Adding Custom Processing

Extend `GeminiProcessor` to modify the prompt or output format:

```python
# In gemini_processor.py
class GeminiProcessor:
    PROMPT_TEMPLATE = """
    Your custom prompt here...
    """
```

### Adjusting Rate Limits

Modify rate limiting in `config.py`:

```python
REQUESTS_PER_MINUTE_LIMIT = 20  # For paid tier
DELAY_BETWEEN_REQUESTS = 3      # Faster processing
```

### Custom Output Format

Extend `ResultManager` to add new output formats:

```python
# In result_manager.py
def save_custom_format(self):
    # Your custom save logic
    pass
```

## 🐛 Troubleshooting

### Rate Limit Errors

```
429 You exceeded your current quota
```

**Solution**: Reduce `MAX_WORKERS` or increase `DELAY_BETWEEN_REQUESTS` in `config.py`

### JSON Parsing Errors

**Solution**: Check logs for malformed responses. The system automatically retries.

### Image Search Failures

**Solution**: Verify Scrapingdog API keys are valid and have quota remaining.

## 📈 Performance Tips

1. **Use Paid API Tiers**: Higher rate limits = faster processing
2. **Adjust Workers**: More APIs = more workers possible
3. **Optimize DPI**: Lower DPI = faster processing (but lower quality)
4. **Batch Processing**: Process multiple PDFs in sequence

## 🤝 Contributing

To add new features:

1. Create a new module file
2. Add configuration options to `config.py`
3. Import and integrate in `main.py`
4. Add tests and documentation

## 📄 License

This project is provided as-is for educational and research purposes.

## 🙏 Acknowledgments

- Google Gemini AI for content generation
- Scrapingdog for image search API
- pypdfium2 for PDF processing