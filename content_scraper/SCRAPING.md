# Web Scraping Documentation

## Overview

The content scraper service provides web scraping capabilities for extracting gaming content from various websites. It uses BeautifulSoup for static HTML content extraction with plans for Selenium fallback for JavaScript-heavy sites.

## Supported Sites

### Gaming & Guide Sites
- **GameFAQs** (gamefaqs.com) - Game guides and walkthroughs
- **IGN** (ign.com) - Game reviews and guides  
- **GameSpot** (gamespot.com) - Game content and reviews
- **Polygon** (polygon.com) - Gaming news and guides
- **Kotaku** (kotaku.com) - Gaming articles
- **PC Gamer** (pcgamer.com) - PC gaming content
- **Rock Paper Shotgun** (rockpapershotgun.com) - PC gaming articles
- **Eurogamer** (eurogamer.net) - European gaming content
- **Reddit** (reddit.com) - Gaming community posts
- **Steam Community** (steam.com) - User guides and discussions
- **Metacritic** (metacritic.com) - Game reviews
- **Giant Bomb** (giantbomb.com) - Gaming content

### General Support
- Most static HTML websites with gaming content
- Sites that don't heavily rely on JavaScript for content rendering

## API Endpoints

### POST /api/v1/scrape

Scrape content from a given URL.

**Request Body:**
```json
{
  "url": "https://example.com/game-guide",
  "game_id": "optional-game-identifier",
  "content_type": "guide"
}
```

**Response (Success):**
```json
{
  "success": true,
  "content_id": "uuid-generated-id",
  "title": "Extracted Page Title",
  "content": "Cleaned and extracted text content...",
  "images": [
    "https://example.com/image1.jpg",
    "https://example.com/image2.png"
  ],
  "metadata": {
    "scraper": "BeautifulSoup",
    "content_length": 1500,
    "image_count": 2
  }
}
```

**Response (Error):**
```json
{
  "success": false,
  "error": "Invalid URL: URL must include protocol (http:// or https://)"
}
```

### POST /api/v1/validate-url

Validate if a URL is suitable for scraping.

**Request:**
```
POST /api/v1/validate-url?url=https://example.com
```

**Response:**
```json
{
  "url": "https://example.com",
  "is_valid": true,
  "can_handle": true,
  "error": null,
  "normalized_url": "https://example.com"
}
```

### GET /api/v1/status

Get scraping service status and capabilities.

**Response:**
```json
{
  "service": "scraping",
  "status": "ready",
  "scraper_type": "BeautifulSoup",
  "supported_sites": ["GameFAQs (gamefaqs.com)", "..."],
  "features": [
    "Text extraction and cleaning",
    "Image detection and validation",
    "URL validation",
    "Content filtering",
    "Error handling"
  ]
}
```

## Content Extraction Features

### Text Extraction
- **Smart Content Detection**: Identifies main content areas using semantic HTML tags
- **Noise Removal**: Filters out navigation, ads, and sidebar content
- **Text Cleaning**: Removes extra whitespace and formats content properly
- **Title Extraction**: Extracts page titles from multiple sources (h1, title tag, meta tags)

### Image Processing
- **Format Support**: JPG, PNG, GIF, WebP, BMP
- **Size Filtering**: Excludes small images (< 100x100px) likely to be icons/ads
- **Content Validation**: Filters out ad banners, logos, and social media buttons
- **URL Resolution**: Converts relative URLs to absolute URLs
- **Limit Control**: Maximum 20 images per page to prevent overload

### URL Validation
- **Protocol Check**: Ensures HTTP/HTTPS protocols
- **Domain Validation**: Validates domain format
- **Pattern Filtering**: Blocks known problematic patterns (PDFs, admin pages, etc.)
- **Normalization**: Standardizes URL format for consistent processing

## Output Formats

### Scraped Content Structure
```python
@dataclass
class ScrapedContent:
    title: str              # Extracted page title
    content: str            # Cleaned text content
    images: List[str]       # List of image URLs
    url: str               # Original URL
    success: bool          # Scraping success status
    error: Optional[str]   # Error message if failed
    metadata: Optional[Dict] # Additional scraping metadata
```

### Content Cleaning Rules
- Remove script, style, navigation elements
- Filter out elements with ad/social patterns
- Preserve paragraph structure with line breaks
- Remove lines shorter than 10 characters
- Limit content to substantial text (minimum 50 characters)

### Image Filtering Rules
- Exclude images with ad/banner/logo patterns in URL or alt text
- Skip images smaller than 100x100 pixels
- Limit file size to 5MB maximum
- Validate image content-type headers
- Maximum 20 images per page

## Error Handling

### Common Error Types
- **Invalid URL**: Malformed or unsupported URL format
- **Network Errors**: Timeout, connection refused, DNS errors
- **Content Errors**: No content found, insufficient content
- **JavaScript Required**: Page requires JavaScript rendering
- **Access Denied**: 403/401 HTTP status codes
- **Rate Limited**: 429 HTTP status code

### Error Response Format
All errors return a consistent format:
```json
{
  "success": false,
  "error": "Descriptive error message"
}
```

## Usage Examples

### Basic Scraping
```bash
curl -X POST "http://localhost:8000/api/v1/scrape" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://gamefaqs.gamespot.com/pc/example-guide",
    "game_id": "example-game"
  }'
```

### URL Validation
```bash
curl -X POST "http://localhost:8000/api/v1/validate-url?url=https://example.com"
```

### Service Status
```bash
curl -X GET "http://localhost:8000/api/v1/status"
```

## Limitations

### Current Limitations
- **JavaScript Sites**: Cannot scrape content that requires JavaScript execution
- **Dynamic Content**: Limited support for AJAX-loaded content
- **Rate Limiting**: No built-in rate limiting (implement at API gateway level)
- **Authentication**: No support for sites requiring login
- **CAPTCHA**: Cannot handle CAPTCHA-protected sites

### Planned Improvements
- Selenium fallback for JavaScript-heavy sites
- Rate limiting and request queuing
- Content caching to avoid re-scraping
- Support for more image formats and processing
- Better content quality scoring

## Configuration

### Environment Variables
- `SCRAPER_TIMEOUT`: Request timeout in seconds (default: 30)
- `MAX_IMAGES_PER_PAGE`: Maximum images to extract (default: 20)
- `MIN_CONTENT_LENGTH`: Minimum content length to consider valid (default: 50)

### Scraper Settings
```python
# Initialize with custom timeout
scraper = BeautifulSoupScraper(timeout=60)

# Image handler limits
ImageHandler.MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ImageHandler.MIN_WIDTH = 100
ImageHandler.MIN_HEIGHT = 100
```