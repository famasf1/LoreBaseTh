"""
Scraping API routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import logging
import uuid

from scrapers import BeautifulSoupScraper, URLValidator

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["scraping"])

class ScrapeRequest(BaseModel):
    url: str
    game_id: Optional[str] = None
    content_type: Optional[str] = "guide"

class ScrapeResponse(BaseModel):
    success: bool
    content_id: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    images: Optional[List[str]] = []
    error: Optional[str] = None
    metadata: Optional[dict] = None

# Initialize scraper
scraper = BeautifulSoupScraper(timeout=30)

@router.post("/scrape", response_model=ScrapeResponse)
async def scrape_content(request: ScrapeRequest):
    """
    Scrape content from a given URL using BeautifulSoup
    
    Args:
        request: ScrapeRequest containing URL and optional parameters
        
    Returns:
        ScrapeResponse with extracted content or error details
    """
    logger.info(f"Scraping request received for URL: {request.url}")
    
    try:
        # Validate URL first
        is_valid, error_msg = URLValidator.validate_url(request.url)
        if not is_valid:
            logger.warning(f"Invalid URL: {request.url} - {error_msg}")
            return ScrapeResponse(
                success=False,
                error=f"Invalid URL: {error_msg}"
            )
        
        # Check if scraper can handle this URL
        if not scraper.can_handle(request.url):
            logger.warning(f"URL may require JavaScript rendering: {request.url}")
            return ScrapeResponse(
                success=False,
                error="URL may require JavaScript rendering - try Selenium scraper"
            )
        
        # Perform scraping
        logger.debug(f"Processing scrape request for game_id: {request.game_id}")
        result = await scraper.scrape(request.url)
        
        if result.success:
            # Generate content ID for successful scrapes
            content_id = str(uuid.uuid4())
            
            response = ScrapeResponse(
                success=True,
                content_id=content_id,
                title=result.title,
                content=result.content,
                images=result.images,
                metadata=result.metadata
            )
            
            logger.info(f"Scraping completed successfully for URL: {request.url}")
            logger.info(f"Extracted {len(result.content)} characters and {len(result.images)} images")
            
        else:
            response = ScrapeResponse(
                success=False,
                error=result.error
            )
            logger.warning(f"Scraping failed for URL: {request.url} - {result.error}")
        
        return response
        
    except Exception as e:
        logger.error(f"Scraping failed for URL {request.url}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")

@router.get("/status")
async def get_scraping_status():
    """Get scraping service status and supported sites"""
    logger.debug("Scraping status requested")
    
    supported_sites = [
        "GameFAQs (gamefaqs.com)",
        "IGN (ign.com)",
        "GameSpot (gamespot.com)", 
        "Polygon (polygon.com)",
        "Kotaku (kotaku.com)",
        "PC Gamer (pcgamer.com)",
        "Rock Paper Shotgun (rockpapershotgun.com)",
        "Eurogamer (eurogamer.net)",
        "Reddit (reddit.com)",
        "Steam Community (steam.com)",
        "Metacritic (metacritic.com)",
        "Giant Bomb (giantbomb.com)",
        "Most static HTML gaming sites"
    ]
    
    return {
        "service": "scraping",
        "status": "ready",
        "scraper_type": "BeautifulSoup",
        "supported_sites": supported_sites,
        "features": [
            "Text extraction and cleaning",
            "Image detection and validation", 
            "URL validation",
            "Content filtering",
            "Error handling"
        ]
    }

@router.post("/validate-url")
async def validate_url(url: str):
    """
    Validate if a URL is suitable for scraping
    
    Args:
        url: URL to validate
        
    Returns:
        Validation result with details
    """
    logger.debug(f"URL validation requested for: {url}")
    
    is_valid, error_msg = URLValidator.validate_url(url)
    can_handle = scraper.can_handle(url) if is_valid else False
    
    return {
        "url": url,
        "is_valid": is_valid,
        "can_handle": can_handle,
        "error": error_msg if not is_valid else None,
        "normalized_url": URLValidator.normalize_url(url) if is_valid else None
    }