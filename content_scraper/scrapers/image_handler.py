"""
Image detection and download functionality
"""

import re
import aiohttp
import asyncio
from urllib.parse import urljoin, urlparse
from typing import List, Set, Optional
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)


class ImageHandler:
    """Handles image detection, validation, and downloading"""
    
    # Supported image formats
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}
    
    # Minimum image dimensions to consider
    MIN_WIDTH = 100
    MIN_HEIGHT = 100
    
    # Maximum file size (5MB)
    MAX_FILE_SIZE = 5 * 1024 * 1024
    
    # Patterns to exclude (ads, icons, etc.)
    EXCLUDE_PATTERNS = [
        r'ad[s]?[-_]',
        r'banner',
        r'logo',
        r'icon',
        r'avatar',
        r'thumb',
        r'social',
        r'share',
        r'button'
    ]
    
    @staticmethod
    async def extract_images(soup: BeautifulSoup, base_url: str) -> List[str]:
        """
        Extract image URLs from HTML
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative URLs
            
        Returns:
            List of image URLs
        """
        try:
            image_urls: Set[str] = set()
            
            # Find all img tags
            img_tags = soup.find_all('img')
            
            for img in img_tags:
                src = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
                
                if src:
                    # Resolve relative URLs
                    full_url = urljoin(base_url, src)
                    
                    # Validate image URL
                    if ImageHandler._is_valid_image_url(full_url, img):
                        image_urls.add(full_url)
            
            # Also check for images in CSS background-image properties
            style_images = ImageHandler._extract_css_images(soup, base_url)
            image_urls.update(style_images)
            
            # Convert to list and limit number of images
            image_list = list(image_urls)[:20]  # Limit to 20 images max
            
            logger.info(f"Found {len(image_list)} valid images")
            return image_list
            
        except Exception as e:
            logger.error(f"Image extraction error: {str(e)}")
            return []
    
    @staticmethod
    def _is_valid_image_url(url: str, img_tag=None) -> bool:
        """
        Validate if URL points to a valid image
        
        Args:
            url: Image URL to validate
            img_tag: Optional img tag for additional validation
            
        Returns:
            True if URL is valid for downloading
        """
        try:
            # Check URL format
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                return False
            
            # Check file extension
            path = parsed.path.lower()
            if not any(path.endswith(ext) for ext in ImageHandler.SUPPORTED_FORMATS):
                # Some images don't have extensions, check if it looks like an image URL
                if not re.search(r'(image|img|photo|picture)', url.lower()):
                    return False
            
            # Check for excluded patterns
            for pattern in ImageHandler.EXCLUDE_PATTERNS:
                if re.search(pattern, url.lower()):
                    return False
            
            # Check img tag attributes if available
            if img_tag:
                # Skip very small images (likely icons/ads)
                width = img_tag.get('width')
                height = img_tag.get('height')
                
                if width and height:
                    try:
                        w, h = int(width), int(height)
                        if w < ImageHandler.MIN_WIDTH or h < ImageHandler.MIN_HEIGHT:
                            return False
                    except ValueError:
                        pass  # Ignore if width/height are not numbers
                
                # Check alt text for excluded content
                alt = img_tag.get('alt', '').lower()
                for pattern in ImageHandler.EXCLUDE_PATTERNS:
                    if re.search(pattern, alt):
                        return False
            
            return True
            
        except Exception as e:
            logger.error(f"Image URL validation error: {str(e)}")
            return False
    
    @staticmethod
    def _extract_css_images(soup: BeautifulSoup, base_url: str) -> Set[str]:
        """Extract images from CSS background-image properties"""
        image_urls: Set[str] = set()
        
        try:
            # Find all elements with style attributes
            styled_elements = soup.find_all(attrs={'style': True})
            
            for element in styled_elements:
                style = element.get('style', '')
                
                # Look for background-image URLs
                matches = re.findall(r'background-image:\s*url\(["\']?([^"\']+)["\']?\)', style)
                
                for match in matches:
                    full_url = urljoin(base_url, match)
                    if ImageHandler._is_valid_image_url(full_url):
                        image_urls.add(full_url)
            
            return image_urls
            
        except Exception as e:
            logger.error(f"CSS image extraction error: {str(e)}")
            return set()
    
    @staticmethod
    async def validate_image_url(url: str) -> bool:
        """
        Validate image URL by checking headers
        
        Args:
            url: Image URL to validate
            
        Returns:
            True if image is accessible and valid
        """
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.head(url) as response:
                    if response.status != 200:
                        return False
                    
                    # Check content type
                    content_type = response.headers.get('content-type', '').lower()
                    if not content_type.startswith('image/'):
                        return False
                    
                    # Check file size
                    content_length = response.headers.get('content-length')
                    if content_length:
                        size = int(content_length)
                        if size > ImageHandler.MAX_FILE_SIZE:
                            logger.warning(f"Image too large: {size} bytes")
                            return False
                    
                    return True
                    
        except Exception as e:
            logger.error(f"Image validation error for {url}: {str(e)}")
            return False
    
    @staticmethod
    async def download_image(url: str) -> Optional[bytes]:
        """
        Download image data
        
        Args:
            url: Image URL to download
            
        Returns:
            Image data as bytes or None if failed
        """
        try:
            timeout = aiohttp.ClientTimeout(total=30)
            
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url) as response:
                    if response.status != 200:
                        logger.error(f"Failed to download image: HTTP {response.status}")
                        return None
                    
                    # Check content type
                    content_type = response.headers.get('content-type', '').lower()
                    if not content_type.startswith('image/'):
                        logger.error(f"Invalid content type: {content_type}")
                        return None
                    
                    # Read image data
                    data = await response.read()
                    
                    # Check size
                    if len(data) > ImageHandler.MAX_FILE_SIZE:
                        logger.error(f"Image too large: {len(data)} bytes")
                        return None
                    
                    logger.info(f"Downloaded image: {len(data)} bytes")
                    return data
                    
        except Exception as e:
            logger.error(f"Image download error for {url}: {str(e)}")
            return None