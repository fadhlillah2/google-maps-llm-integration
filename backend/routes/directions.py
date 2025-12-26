"""
Google Maps Directions API endpoints.
"""

from fastapi import APIRouter, Depends, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
import logging

from backend.services.google_maps import GoogleMapsService
from backend.services.response_formatter import ResponseFormatter
from backend.models.directions import (
    DirectionsRequest,
    DirectionsResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)

# Rate limiter instance
limiter = Limiter(key_func=get_remote_address)


def get_google_maps_service() -> GoogleMapsService:
    """Dependency to get Google Maps service instance."""
    return GoogleMapsService()


def get_response_formatter() -> ResponseFormatter:
    """Dependency to get response formatter instance."""
    return ResponseFormatter()


@router.post(
    "",
    response_model=DirectionsResponse,
    summary="Get Directions",
    description="Get directions between two locations"
)
@limiter.limit("30/minute")
async def get_directions(
    request: Request,
    directions_request: DirectionsRequest,
    maps_service: GoogleMapsService = Depends(get_google_maps_service),
    formatter: ResponseFormatter = Depends(get_response_formatter)
) -> DirectionsResponse:
    """
    Get directions between two locations.

    - **origin**: Starting location (address, place name, or "lat,lng")
    - **destination**: Ending location (address, place name, or "lat,lng")
    - **mode**: Travel mode (driving, walking, bicycling, transit)
    - **waypoints**: Optional list of intermediate stops
    - **avoid**: Optional features to avoid (tolls, highways, ferries)
    - **alternatives**: Whether to request alternative routes
    """
    logger.info(
        f"Directions request: {directions_request.origin} -> "
        f"{directions_request.destination} ({directions_request.mode})"
    )

    # Convert avoid enum values to strings
    avoid_list = None
    if directions_request.avoid:
        avoid_list = [a.value for a in directions_request.avoid]

    result = maps_service.get_directions(
        origin=directions_request.origin,
        destination=directions_request.destination,
        mode=directions_request.mode.value,
        waypoints=directions_request.waypoints,
        avoid=avoid_list,
        alternatives=directions_request.alternatives
    )

    if not result["success"]:
        return DirectionsResponse(
            success=False,
            message=f"Failed to get directions: {result.get('error', 'Unknown error')}",
            routes=[],
            llm_summary=f"Error getting directions: {result.get('error', 'Unknown error')}"
        )

    if not result["routes"]:
        return DirectionsResponse(
            success=False,
            message="No route found",
            routes=[],
            llm_summary=(
                f"No route found from {directions_request.origin} "
                f"to {directions_request.destination}. "
                "Please check the addresses and try again."
            )
        )

    # Format routes
    routes = [
        formatter.format_route(r, directions_request.mode.value)
        for r in result["routes"]
    ]

    # Generate LLM-friendly summary
    llm_summary = formatter.generate_directions_summary(
        routes,
        directions_request.origin,
        directions_request.destination,
        directions_request.mode.value
    )

    return DirectionsResponse(
        success=True,
        message=f"Found {len(routes)} route(s)",
        routes=routes,
        llm_summary=llm_summary
    )
