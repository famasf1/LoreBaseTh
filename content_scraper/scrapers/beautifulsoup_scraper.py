"""
BeautifulSoup-based web scraper implementation
"""

import aiohttp
import asyncio
from bs4 import BeautifulSoup
from typing import Optional
import logging

from .base_scraper import BaseScraper, ScrapedContent
from .url_validator import URLValidator
from .content_extractor import ContentExtractor
from .image_handler import ImageHandler

logger = logging.getLogger(__name__)


class BeautifulSoupScraper(BaseScraper):
    """BeautifulSoup-based scraper for static content"""
    
    def __init__(self, timeout: int = 30):
        """
        Initialize scraper
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def can_handle(self, url: str) -> bool:
        """
        Check if this scraper can handle the URL
        BeautifulSoup can handle most static HTML content
        
        Args:
            url: URL to check
            
        Returns:
            True if URL is valid and not known to require JavaScript
        """
        is_valid, _ = URLValidator.validate_url(url)
        if not is_valid:
            return False
        
        # BeautifulSoup works well for most sites except heavy JavaScript apps
        # We'll assume it can handle most URLs unless specifically excluded
        js_heavy_patterns = [
            'spa.',  # Single Page Applications
            'app.',  # App subdomains
            'react.',
            'angular.',
            'vue.'
        ]
        
        url_lower = url.lower()
        for pattern in js_heavy_patterns:
            if pattern in url_lower:
                logger.info(f"URL may require JavaScript rendering: {url}")
                return False
        
        return True
    
    async def scrape(self, url: str) -> ScrapedContent:
        """
        Scrape content from URL using BeautifulSoup
        
        Args:
            url: URL to scrape
            
        Returns:
            ScrapedContent object with extracted data
        """
        logger.info(f"Starting BeautifulSoup scraping for: {url}")
        
        try:
            # Validate and normalize URL
            is_valid, error_msg = URLValidator.validate_url(url)
            if not is_valid:
                return ScrapedContent(
                    title="",
                    content="",
                    images=[],
                    url=url,
                    success=False,
                    error=f"Invalid URL: {error_msg}"
                )
            
            normalized_url = URLValidator.normalize_url(url)
            
            # Fetch HTML content
            html_content = await self._fetch_html(normalized_url)
            if not html_content:
                return ScrapedContent(
                    title="",
                    content="",
                    images=[],
                    url=url,
                    success=False,
                    error="Failed to fetch HTML content"
                )
            
            # Parse HTML
            soup = BeautifulSoup(html_content, 'lxml')
            
            # Extract content
            title = ContentExtractor.extract_title(soup)
            content = ContentExtractor.extract_content(soup)
            images = await ImageHandler.extract_images(soup, normalized_url)
            
            # Validate extracted content
            if not content or len(content.strip()) < 50:
                return ScrapedContent(
                    title=title,
                    content=content,
                    images=images,
                    url=url,
                    success=False,
                    error="Insufficient content extracted - page may require JavaScript"
                )
            
            logger.info(f"Successfully scraped content: {len(content)} chars, {len(images)} images")
            
            return ScrapedContent(
                title=title,
                content=content,
                images=images,
                url=url,
                success=True,
                metadata={
                    'scraper': 'BeautifulSoup',
                    'content_length': len(content),
                    'image_count': len(images)
                }
            )
            
        except Exception as e:
            logger.error(f"BeautifulSoup scraping failed for {url}: {str(e)}")
            return ScrapedContent(
                title="",
                content="",
                images=[],
                url=url,
                success=False,
                error=f"Scraping failed: {str(e)}"
            )
    
    async def _fetch_html(self, url: str) -> Optional[str]:
        """
        Fetch HTML content from URL
        
        Args:
            url: URL to fetch
            
        Returns:
            HTML content as string or None if failed
        """
        try:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            
            async with aiohttp.ClientSession(
                timeout=timeout,
                headers=self.headers
            ) as session:
                async with session.get(url) as response:
                    if response.status != 200:
                        logger.error(f"HTTP {response.status} for {url}")
                        return None
                    
                    # Check content type
                    content_type = response.headers.get('content-type', '').lower()
                    if 'text/html' not in content_type:
                        logger.error(f"Invalid content type: {content_type}")
                        return None
                    
                    # Read content
                    content = await response.text()
                    logger.debug(f"Fetched {len(content)} characters from {url}")
                    
                    return content
                    
        except asyncio.TimeoutError:
            logger.error(f"Timeout fetching {url}")
            return None
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return None