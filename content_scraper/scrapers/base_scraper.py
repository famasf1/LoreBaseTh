"""
Base scraper interface for dependency injection pattern
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class ScrapedContent:
    """Data class for scraped content"""
    title: str
    content: str
    images: List[str]
    url: str
    success: bool
    error: Optional[str] = None
    metadata: Optional[Dict] = None


class BaseScraper(ABC):
    """Abstract base class for all scrapers"""
    
    @abstractmethod
    async def scrape(self, url: str) -> ScrapedContent:
        """
        Scrape content from the given URL
        
        Args:
            url: The URL to scrape
            
        Returns:
            ScrapedContent object with extracted data
        """
        pass
    
    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """
        Check if this scraper can handle the given URL
        
        Args:
            url: The URL to check
            
        Returns:
            True if this scraper can handle the URL
        """
        pass