"""
Google Maps Places API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
import logging

from backend.config import get_settings
from backend.services.google_maps import GoogleMapsService
from backend.services.response_formatter import ResponseFormatter
from backend.models.places import (
    PlaceSearchRequest,
    NearbySearchRequest,
    PlaceSearchResponse,
    PlaceDetailsResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)

# Rate limiter instance (will be configured in main.py)
limiter = Limiter(key_func=get_remote_address)


def get_google_maps_service() -> GoogleMapsService:
    """Dependency to get Google Maps service instance."""
    return GoogleMapsService()


def get_response_formatter() -> ResponseFormatter:
    """Dependency to get response formatter instance."""
    return ResponseFormatter()


@router.post(
    "/search",
    response_model=PlaceSearchResponse,
    summary="Search Places",
    description="Search for places using text query"
)
@limiter.limit("30/minute")
async def search_places(
    request: Request,
    search_request: PlaceSearchRequest,
    maps_service: GoogleMapsService = Depends(get_google_maps_service),
    formatter: ResponseFormatter = Depends(get_response_formatter)
) -> PlaceSearchResponse:
    """
    Search for places using a text query.

    - **query**: Search text (e.g., "Italian restaurants near Times Square")
    - **location**: Optional center point as "lat,lng"
    - **radius**: Search radius in meters (1-50000)
    - **language**: Language code for results
    """
    logger.info(f"Places search request: {search_request.query}")

    result = maps_service.text_search(
        query=search_request.query,
        location=search_request.location,
        radius=search_request.radius,
        language=search_request.language
    )

    if not result["success"]:
        return PlaceSearchResponse(
            success=False,
            message=f"Search failed: {result.get('error', 'Unknown error')}",
            places=[],
            total_results=0,
            llm_summary=f"Error searching for places: {result.get('error', 'Unknown error')}"
        )

    # Format places
    places = [formatter.format_place_result(p) for p in result["results"]]

    # Generate LLM-friendly summary
    llm_summary = formatter.generate_places_summary(
        places,
        search_request.query
    )

    return PlaceSearchResponse(
        success=True,
        message=f"Found {len(places)} place(s)",
        places=places,
        total_results=len(places),
        llm_summary=llm_summary
    )


@router.post(
    "/nearby",
    response_model=PlaceSearchResponse,
    summary="Nearby Search",
    description="Search for places near a specific location"
)
@limiter.limit("30/minute")
async def nearby_search(
    request: Request,
    search_request: NearbySearchRequest,
    maps_service: GoogleMapsService = Depends(get_google_maps_service),
    formatter: ResponseFormatter = Depends(get_response_formatter)
) -> PlaceSearchResponse:
    """
    Search for places near a specific location.

    - **location**: Center point as "lat,lng" (required)
    - **radius**: Search radius in meters (1-50000)
    - **type**: Place type filter (e.g., "restaurant", "cafe")
    - **keyword**: Keyword filter
    """
    logger.info(f"Nearby search at: {search_request.location}")

    result = maps_service.nearby_search(
        location=search_request.location,
        radius=search_request.radius,
        place_type=search_request.type,
        keyword=search_request.keyword
    )

    if not result["success"]:
        return PlaceSearchResponse(
            success=False,
            message=f"Search failed: {result.get('error', 'Unknown error')}",
            places=[],
            total_results=0,
            llm_summary=f"Error searching nearby places: {result.get('error', 'Unknown error')}"
        )

    # Format places
    places = [formatter.format_place_result(p) for p in result["results"]]

    # Generate summary
    query = search_request.keyword or search_request.type or "places"
    llm_summary = formatter.generate_places_summary(
        places,
        f"{query} near {search_request.location}"
    )

    return PlaceSearchResponse(
        success=True,
        message=f"Found {len(places)} nearby place(s)",
        places=places,
        total_results=len(places),
        llm_summary=llm_summary
    )


@router.get(
    "/{place_id}",
    response_model=PlaceDetailsResponse,
    summary="Get Place Details",
    description="Get detailed information about a specific place"
)
@limiter.limit("30/minute")
async def get_place_details(
    request: Request,
    place_id: str,
    maps_service: GoogleMapsService = Depends(get_google_maps_service),
    formatter: ResponseFormatter = Depends(get_response_formatter)
) -> PlaceDetailsResponse:
    """
    Get detailed information about a place.

    - **place_id**: Google Maps place ID
    """
    logger.info(f"Place details request: {place_id}")

    result = maps_service.get_place_details(place_id)

    if not result["success"]:
        return PlaceDetailsResponse(
            success=False,
            message=f"Failed to get details: {result.get('error', 'Unknown error')}",
            place=None,
            llm_summary=f"Error getting place details: {result.get('error', 'Unknown error')}"
        )

    if not result["result"]:
        return PlaceDetailsResponse(
            success=False,
            message="Place not found",
            place=None,
            llm_summary="The requested place was not found."
        )

    # Format place details
    place = formatter.format_place_details(result["result"])

    # Generate summary
    llm_summary = formatter.generate_place_details_summary(place)

    return PlaceDetailsResponse(
        success=True,
        message="Place details retrieved",
        place=place,
        llm_summary=llm_summary
    )
