"""
Thai Game Guide Platform - Content Scraper Service
FastAPI application for web scraping and content extraction
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

from config import settings
from routers.scraping import router as scraping_router
from logging_config import setup_logging
from error_handlers import setup_error_handlers
from middleware import RequestLoggingMiddleware, SecurityHeadersMiddleware, RateLimitingMiddleware

# Setup logging first
setup_logging(
    log_level=settings.log_level,
    log_file=settings.log_file,
    use_json=not settings.debug  # Use JSON format in production
)

# Get logger for this module
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Content Scraper Service",
    description="Web scraping service for Thai Game Guide Platform",
    version="1.0.0"
)

# Setup error handlers
setup_error_handlers(app)

# Add custom middleware (order matters - first added is outermost)
app.add_middleware(SecurityHeadersMiddleware)
if settings.rate_limit_enabled:
    app.add_middleware(RateLimitingMiddleware, calls_per_minute=settings.rate_limit_per_minute)
app.add_middleware(RequestLoggingMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info("FastAPI application initialized with logging and error handling")

# Include routers
app.include_router(scraping_router)
logger.info("API routes configured")

# Startup event
@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info("Content Scraper Service starting up...")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"API will be available at http://{settings.api_host}:{settings.api_port}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Content Scraper Service shutting down...")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    logger.debug("Health check requested")
    return {"status": "healthy", "service": "content_scraper"}

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    logger.debug("Root endpoint accessed")
    return {
        "service": "content_scraper",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

if __name__ == "__main__":
    logger.info(f"Starting server on {settings.api_host}:{settings.api_port}")
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level="debug" if settings.debug else "info"
    )