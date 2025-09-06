# Content Scraper Service

Python-based microservice for web scraping and AI translation of game content for the Thai Game Guide Platform.

## Overview

This service provides automated web content extraction, AI-powered translation to Thai, and structured content delivery through FastAPI endpoints. It supports both BeautifulSoup-based scraping and Selenium fallback for JavaScript-heavy sites.

## Quick Setup

### Prerequisites
- Python 3.8+ (virtual environment already configured)
- OpenAI API key for translation services

### Installation Steps

1. **Activate Virtual Environment**
   ```bash
   # Windows
   Scripts\activate
   
   # Linux/Mac
   source bin/activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

4. **Run Service**
   ```bash
   # Development mode
   python main.py
   
   # Production mode
   uvicorn main:app --host 0.0.0.0 --port 8001
   ```

## Dependencies

### Core Dependencies
- **FastAPI** (0.104.1) - Web framework for API endpoints
- **uvicorn** (0.24.0) - ASGI server for FastAPI
- **pydantic-settings** (2.0.3) - Configuration management
- **requests** (2.31.0) - HTTP client for web scraping
- **beautifulsoup4** (4.12.2) - HTML parsing and content extraction
- **lxml** (4.9.3) - XML/HTML parser backend
- **openai** (1.3.0) - AI translation services

### Optional Dependencies
- **selenium** (4.15.0) - Browser automation for JS-heavy sites
- **webdriver-manager** (4.0.1) - Automatic WebDriver management
- **Pillow** (10.1.0) - Image processing and optimization

## Configuration

### Environment Variables

Create a `.env` file with the following configuration:

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8001
DEBUG=true

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/scraper.log
LOG_FORMAT=standard

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Scraping Configuration
REQUEST_TIMEOUT=30
MAX_RETRIES=3
USER_AGENT=Thai-Game-Guide-Bot/1.0

# Selenium Configuration
SELENIUM_HEADLESS=true
SELENIUM_TIMEOUT=30

# Rate Limiting
RATE_LIMIT_PER_MINUTE=100
RATE_LIMIT_ENABLED=true
```

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `API_HOST` | 0.0.0.0 | Server bind address |
| `API_PORT` | 8001 | Server port |
| `DEBUG` | true | Enable debug mode |
| `LOG_LEVEL` | INFO | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `LOG_FILE` | None | Log file path (console only if not set) |
| `OPENAI_API_KEY` | None | OpenAI API key for translation |
| `REQUEST_TIMEOUT` | 30 | HTTP request timeout in seconds |
| `MAX_RETRIES` | 3 | Maximum retry attempts for failed requests |
| `RATE_LIMIT_PER_MINUTE` | 100 | API rate limit per client IP |

## API Endpoints

### Health Check
```http
GET /health
```
Returns service health status.

### Root Information
```http
GET /
```
Returns service information and documentation links.

### Content Scraping
```http
POST /api/v1/scrape
Content-Type: application/json

{
  "url": "https://example.com/game-guide",
  "target_language": "th",
  "game_id": "optional-game-id"
}
```

**Response:**
```json
{
  "content_id": "generated-id",
  "title": "Translated Title",
  "content": "Translated content...",
  "images": ["image1.jpg", "image2.png"],
  "confidence": 0.95,
  "source_url": "https://example.com/game-guide"
}
```

## Features

### Web Scraping
- **BeautifulSoup Integration**: Fast HTML parsing and content extraction
- **Selenium Fallback**: Handles JavaScript-heavy websites
- **Image Detection**: Automatically finds and downloads images
- **Content Cleaning**: Removes ads, navigation, and irrelevant content

### AI Translation
- **OpenAI Integration**: High-quality translation using GPT models
- **Quality Scoring**: Confidence metrics for translation accuracy
- **Fallback Support**: Google Translate API as backup option

### Error Handling
- **Structured Logging**: JSON-formatted logs with request tracking
- **Comprehensive Error Responses**: Detailed error information with unique IDs
- **Retry Logic**: Automatic retry for transient failures
- **Rate Limiting**: Built-in protection against abuse

### Security
- **Security Headers**: OWASP-recommended HTTP security headers
- **Request Validation**: Input sanitization and validation
- **Rate Limiting**: Per-IP request throttling
- **Error Sanitization**: Safe error messages without sensitive data

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/
```

### Code Quality
```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .
```

### Debugging
- Set `DEBUG=true` in `.env` for detailed logging
- Use `LOG_LEVEL=DEBUG` for verbose output
- Check logs in `logs/scraper.log` (if configured)

## Deployment

### Docker
```bash
# Build image
docker build -t content-scraper .

# Run container
docker run -p 8001:8001 --env-file .env content-scraper
```

### Production Considerations
- Set `DEBUG=false` in production
- Use `LOG_FORMAT=json` for structured logging
- Configure proper rate limiting
- Set up log rotation and monitoring
- Use environment-specific `.env` files

## Troubleshooting

### Common Issues

**Service won't start:**
- Check if port 8001 is available
- Verify virtual environment is activated
- Ensure all dependencies are installed

**Scraping fails:**
- Verify target URL is accessible
- Check if site requires JavaScript (use Selenium)
- Review rate limiting settings

**Translation errors:**
- Verify OpenAI API key is valid
- Check API quota and billing
- Review request timeout settings

**High memory usage:**
- Reduce concurrent scraping operations
- Enable Selenium headless mode
- Monitor image processing operations

### Logs and Monitoring

Logs are structured with the following fields:
- `timestamp`: ISO 8601 timestamp
- `level`: Log level (INFO, WARNING, ERROR)
- `message`: Human-readable message
- `request_id`: Unique request identifier
- `url`: Target URL (for scraping operations)
- `duration`: Operation duration in seconds

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review logs for error details
3. Verify configuration settings
4. Test with simple URLs first