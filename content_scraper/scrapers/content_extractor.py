"""
Content extraction and cleaning utilities
"""

import re
from typing import List, Optional
from bs4 import BeautifulSoup, Tag, NavigableString
import logging

logger = logging.getLogger(__name__)


class ContentExtractor:
    """Extracts and cleans text content from HTML"""
    
    # Tags that typically contain main content
    CONTENT_TAGS = [
        'article', 'main', 'section', 'div[class*="content"]',
        'div[class*="article"]', 'div[class*="post"]', 'div[class*="guide"]',
        'div[id*="content"]', 'div[id*="article"]', 'div[id*="main"]'
    ]
    
    # Tags to remove completely
    REMOVE_TAGS = [
        'script', 'style', 'nav', 'header', 'footer', 'aside',
        'form', 'button', 'input', 'select', 'textarea',
        'iframe', 'embed', 'object', 'applet'
    ]
    
    # Class/ID patterns that usually contain ads or navigation
    NOISE_PATTERNS = [
        r'ad[s]?[-_]',
        r'advertisement',
        r'sponsor',
        r'promo',
        r'sidebar',
        r'navigation',
        r'menu',
        r'breadcrumb',
        r'social',
        r'share',
        r'comment',
        r'related',
        r'recommend'
    ]
    
    @staticmethod
    def extract_title(soup: BeautifulSoup) -> str:
        """
        Extract page title from HTML
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Extracted title
        """
        try:
            # Try different title sources in order of preference
            title_sources = [
                soup.find('h1'),
                soup.find('title'),
                soup.find('meta', {'property': 'og:title'}),
                soup.find('meta', {'name': 'title'})
            ]
            
            for source in title_sources:
                if source:
                    if source.name == 'meta':
                        title = source.get('content', '')
                    else:
                        title = source.get_text(strip=True)
                    
                    if title and len(title.strip()) > 0:
                        # Clean up title
                        title = ContentExtractor._clean_text(title)
                        return title[:200]  # Limit title length
            
            return "Untitled"
            
        except Exception as e:
            logger.error(f"Title extraction error: {str(e)}")
            return "Untitled"
    
    @staticmethod
    def extract_content(soup: BeautifulSoup) -> str:
        """
        Extract main content from HTML
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Extracted and cleaned content
        """
        try:
            # Remove unwanted tags
            for tag_name in ContentExtractor.REMOVE_TAGS:
                for tag in soup.find_all(tag_name):
                    tag.decompose()
            
            # Remove elements with noise patterns
            ContentExtractor._remove_noise_elements(soup)
            
            # Try to find main content area
            content_element = ContentExtractor._find_main_content(soup)
            
            if content_element:
                text = ContentExtractor._extract_text_from_element(content_element)
            else:
                # Fallback: extract from body
                body = soup.find('body')
                if body:
                    text = ContentExtractor._extract_text_from_element(body)
                else:
                    text = soup.get_text()
            
            # Clean and format text
            cleaned_text = ContentExtractor._clean_text(text)
            return cleaned_text
            
        except Exception as e:
            logger.error(f"Content extraction error: {str(e)}")
            return ""
    
    @staticmethod
    def _find_main_content(soup: BeautifulSoup) -> Optional[Tag]:
        """Find the main content container"""
        # Try content selectors in order of preference
        for selector in ContentExtractor.CONTENT_TAGS:
            elements = soup.select(selector)
            if elements:
                # Return the element with most text content
                best_element = max(elements, key=lambda x: len(x.get_text()))
                if len(best_element.get_text().strip()) > 100:
                    return best_element
        
        return None
    
    @staticmethod
    def _remove_noise_elements(soup: BeautifulSoup):
        """Remove elements that match noise patterns"""
        for element in soup.find_all():
            if element.name and (element.get('class') or element.get('id')):
                classes = ' '.join(element.get('class', []))
                element_id = element.get('id', '')
                combined = f"{classes} {element_id}".lower()
                
                for pattern in ContentExtractor.NOISE_PATTERNS:
                    if re.search(pattern, combined):
                        element.decompose()
                        break
    
    @staticmethod
    def _extract_text_from_element(element: Tag) -> str:
        """Extract text from element while preserving some structure"""
        texts = []
        
        for child in element.descendants:
            if isinstance(child, NavigableString):
                text = child.strip()
                if text:
                    texts.append(text)
            elif isinstance(child, Tag):
                # Add line breaks for block elements
                if child.name in ['p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'br']:
                    texts.append('\n')
        
        return ' '.join(texts)
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean and normalize text content"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove multiple line breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        # Remove very short lines (likely navigation/ads)
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if len(line) > 10:  # Keep lines with substantial content
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)