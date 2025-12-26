"""
FastAPI dependency injection container.
Provides shared dependencies for routes.
"""

from functools import lru_cache
from backend.config import Settings, get_settings
from backend.services.google_maps import GoogleMapsService


@lru_cache()
def get_google_maps_service() -> GoogleMapsService:
    """Get cached Google Maps service instance."""
    return GoogleMapsService()


def get_settings_dependency() -> Settings:
    """Dependency for injecting settings into routes."""
    return get_settings()
