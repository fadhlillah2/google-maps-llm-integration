"""
Google Maps LLM Integration API
FastAPI application entry point.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from backend.config import get_settings
from backend.routes import health_router, places_router, directions_router
from backend.middleware.logging import LoggingMiddleware
from backend.middleware.rate_limiter import limiter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Runs on startup and shutdown.
    """
    # Startup
    logger.info("Starting Google Maps LLM Integration API...")
    settings = get_settings()
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"Rate limit: {settings.rate_limit_per_minute}/minute")

    yield

    # Shutdown
    logger.info("Shutting down Google Maps LLM Integration API...")


# Create FastAPI application
app = FastAPI(
    title="Google Maps LLM Integration API",
    description=(
        "A secure FastAPI backend for Google Maps integration with LLM tools. "
        "Provides endpoints for place search, place details, and directions."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Get settings
settings = get_settings()

# Configure rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# Include routers
app.include_router(health_router, tags=["Health"])
app.include_router(places_router, prefix="/api/v1/places", tags=["Places"])
app.include_router(directions_router, prefix="/api/v1/directions", tags=["Directions"])


@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Google Maps LLM Integration API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
