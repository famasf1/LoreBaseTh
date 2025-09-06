"""
URL validation utilities
"""

import re
from urllib.parse import urlparse
from typing import Tuple
import logging

logger = logging.getLogger(__name__)


class URLValidator:
    """Validates and normalizes URLs for scraping"""
    
    # Common gaming and guide sites patterns
    SUPPORTED_DOMAINS = [
        'gamefaqs.com',
        'ign.com', 
        'gamespot.com',
        'polygon.com',
        'kotaku.com',
        'destructoid.com',
        'pcgamer.com',
        'rockpapershotgun.com',
        'eurogamer.net',
        'gamesindustry.biz',
        'gamasutra.com',
        'reddit.com',
        'steam.com',
        'metacritic.com',
        'giantbomb.com'
    ]
    
    # URL patterns that are likely to be blocked or problematic
    BLOCKED_PATTERNS = [
        r'\.pdf$',
        r'\.doc[x]?$',
        r'\.xls[x]?$',
        r'\.ppt[x]?$',
        r'/api/',
        r'/admin/',
        r'/login',
        r'/register'
    ]
    
    @staticmethod
    def validate_url(url: str) -> Tuple[bool, str]:
        """
        Validate if URL is suitable for scraping
        
        Args:
            url: URL to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Basic URL format validation
            parsed = urlparse(url)
            
            if not parsed.scheme:
                return False, "URL must include protocol (http:// or https://)"
            
            if parsed.scheme not in ['http', 'https']:
                return False, "Only HTTP and HTTPS protocols are supported"
            
            if not parsed.netloc:
                return False, "URL must include a valid domain"
            
            # Check for blocked patterns
            for pattern in URLValidator.BLOCKED_PATTERNS:
                if re.search(pattern, url, re.IGNORECASE):
                    return False, f"URL matches blocked pattern: {pattern}"
            
            # Check if domain is in supported list (optional - can scrape others too)
            domain = parsed.netloc.lower()
            is_known_domain = any(supported in domain for supported in URLValidator.SUPPORTED_DOMAINS)
            
            if is_known_domain:
                logger.info(f"URL from known gaming domain: {domain}")
            else:
                logger.info(f"URL from unknown domain: {domain} - will attempt scraping")
            
            return True, ""
            
        except Exception as e:
            logger.error(f"URL validation error: {str(e)}")
            return False, f"URL validation failed: {str(e)}"
    
    @staticmethod
    def normalize_url(url: str) -> str:
        """
        Normalize URL for consistent processing
        
        Args:
            url: URL to normalize
            
        Returns:
            Normalized URL
        """
        try:
            # Add protocol if missing
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Parse and rebuild to normalize
            parsed = urlparse(url)
            
            # Remove fragment (anchor)
            normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            
            # Add query parameters if they exist
            if parsed.query:
                normalized += f"?{parsed.query}"
            
            return normalized
            
        except Exception as e:
            logger.error(f"URL normalization error: {str(e)}")
            return url  # Return original if normalization fails