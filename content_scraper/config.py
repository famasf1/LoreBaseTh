"""
Configuration settings for the Content Scraper Service
"""

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8001
    debug: bool = True
    
    # Logging Configuration
    log_level: str = "INFO"
    log_file: Optional[str] = None
    log_format: str = "standard"  # "standard", "detailed", or "json"
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    
    # Scraping Configuration
    request_timeout: int = 30
    max_retries: int = 3
    user_agent: str = "Thai-Game-Guide-Bot/1.0"
    
    # Rate Limiting Configuration
    rate_limit_per_minute: int = 100
    rate_limit_enabled: bool = True
    
    # Selenium Configuration
    selenium_headless: bool = True
    selenium_timeout: int = 30
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Global settings instance
settings = Settings()