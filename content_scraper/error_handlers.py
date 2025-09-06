"""
Error handling utilities and middleware for the Content Scraper Service
Provides structured error responses and comprehensive error logging
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
import traceback
import uuid
from datetime import datetime
from typing import Union, Dict, Any

logger = logging.getLogger(__name__)

class ScrapingError(Exception):
    """Custom exception for scraping-related errors"""
    def __init__(self, message: str, url: str = None, status_code: int = 500, error_code: str = "SCRAPING_ERROR"):
        self.message = message
        self.url = url
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)

class ValidationError(Exception):
    """Custom exception for validation errors"""
    def __init__(self, message: str, field: str = None, error_code: str = "VALIDATION_ERROR"):
        self.message = message
        self.field = field
        self.error_code = error_code
        super().__init__(self.message)

class TranslationError(Exception):
    """Custom exception for translation-related errors"""
    def __init__(self, message: str, source_text: str = None, target_language: str = None):
        self.message = message
        self.source_text = source_text
        self.target_language = target_language
        super().__init__(self.message)

def generate_error_id() -> str:
    """Generate a unique error ID for tracking"""
    return str(uuid.uuid4())[:8]

def create_error_response(
    status_code: int,
    message: str,
    error_code: str = None,
    details: Dict[str, Any] = None,
    path: str = None
) -> Dict[str, Any]:
    """
    Create a standardized error response
    
    Args:
        status_code: HTTP status code
        message: Error message
        error_code: Application-specific error code
        details: Additional error details
        path: Request path
        
    Returns:
        Standardized error response dictionary
    """
    error_id = generate_error_id()
    
    response = {
        "error": {
            "id": error_id,
            "code": error_code or f"HTTP_{status_code}",
            "message": message,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    }
    
    if details:
        response["error"]["details"] = details
    
    if path:
        response["error"]["path"] = path
        
    return response

async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with structured logging"""
    error_response = create_error_response(
        status_code=exc.status_code,
        message=exc.detail,
        error_code=f"HTTP_{exc.status_code}",
        path=str(request.url.path)
    )
    
    logger.warning(
        f"HTTP {exc.status_code} error",
        extra={
            "error_id": error_response["error"]["id"],
            "url": str(request.url),
            "method": request.method,
            "status_code": exc.status_code,
            "message": exc.detail
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )

async def starlette_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle Starlette HTTP exceptions with structured logging"""
    error_response = create_error_response(
        status_code=exc.status_code,
        message=exc.detail,
        error_code=f"STARLETTE_{exc.status_code}",
        path=str(request.url.path)
    )
    
    logger.warning(
        f"Starlette HTTP {exc.status_code} error",
        extra={
            "error_id": error_response["error"]["id"],
            "url": str(request.url),
            "method": request.method,
            "status_code": exc.status_code,
            "message": exc.detail
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors with detailed field information"""
    error_response = create_error_response(
        status_code=422,
        message="Request validation failed",
        error_code="VALIDATION_ERROR",
        details={"validation_errors": exc.errors()},
        path=str(request.url.path)
    )
    
    logger.warning(
        "Request validation failed",
        extra={
            "error_id": error_response["error"]["id"],
            "url": str(request.url),
            "method": request.method,
            "validation_errors": exc.errors()
        }
    )
    
    return JSONResponse(
        status_code=422,
        content=error_response
    )

async def scraping_exception_handler(request: Request, exc: ScrapingError):
    """Handle custom scraping errors with detailed context"""
    error_response = create_error_response(
        status_code=exc.status_code,
        message=exc.message,
        error_code=exc.error_code,
        details={"target_url": exc.url} if exc.url else None,
        path=str(request.url.path)
    )
    
    logger.error(
        "Scraping operation failed",
        extra={
            "error_id": error_response["error"]["id"],
            "url": str(request.url),
            "method": request.method,
            "target_url": exc.url,
            "error_message": exc.message
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )

async def translation_exception_handler(request: Request, exc: TranslationError):
    """Handle translation errors"""
    error_response = create_error_response(
        status_code=500,
        message=exc.message,
        error_code="TRANSLATION_ERROR",
        details={
            "source_text": exc.source_text[:100] + "..." if exc.source_text and len(exc.source_text) > 100 else exc.source_text,
            "target_language": exc.target_language
        },
        path=str(request.url.path)
    )
    
    logger.error(
        "Translation operation failed",
        extra={
            "error_id": error_response["error"]["id"],
            "url": str(request.url),
            "method": request.method,
            "target_language": exc.target_language,
            "error_message": exc.message
        }
    )
    
    return JSONResponse(
        status_code=500,
        content=error_response
    )

async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions with full error tracking"""
    error_response = create_error_response(
        status_code=500,
        message="Internal server error",
        error_code="INTERNAL_ERROR",
        path=str(request.url.path)
    )
    
    logger.error(
        "Unhandled exception occurred",
        extra={
            "error_id": error_response["error"]["id"],
            "url": str(request.url),
            "method": request.method,
            "exception_type": type(exc).__name__,
            "exception_message": str(exc),
            "traceback": traceback.format_exc()
        }
    )
    
    return JSONResponse(
        status_code=500,
        content=error_response
    )

def setup_error_handlers(app):
    """
    Setup comprehensive error handlers for the FastAPI application
    
    Args:
        app: FastAPI application instance
    """
    # Order matters - more specific handlers first
    app.add_exception_handler(ScrapingError, scraping_exception_handler)
    app.add_exception_handler(TranslationError, translation_exception_handler)
    app.add_exception_handler(ValidationError, validation_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, starlette_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
    
    logger.info("Comprehensive error handlers configured with structured logging")