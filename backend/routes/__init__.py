"""
FastAPI route handlers.
"""

from backend.routes.health import router as health_router
from backend.routes.places import router as places_router
from backend.routes.directions import router as directions_router

__all__ = [
    "health_router",
    "places_router",
    "directions_router",
]
