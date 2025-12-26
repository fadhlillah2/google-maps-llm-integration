"""
Pydantic models for Google Maps Directions API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from backend.models.common import BaseResponse


class TravelMode(str, Enum):
    """Available travel modes for directions."""

    DRIVING = "driving"
    WALKING = "walking"
    BICYCLING = "bicycling"
    TRANSIT = "transit"


class AvoidFeature(str, Enum):
    """Features to avoid in route planning."""

    TOLLS = "tolls"
    HIGHWAYS = "highways"
    FERRIES = "ferries"
    INDOOR = "indoor"


class DirectionsRequest(BaseModel):
    """Request model for directions."""

    origin: str = Field(
        ...,
        description="Starting location (address, place name, or 'lat,lng')",
        min_length=1,
        max_length=500
    )
    destination: str = Field(
        ...,
        description="Ending location (address, place name, or 'lat,lng')",
        min_length=1,
        max_length=500
    )
    mode: TravelMode = Field(
        default=TravelMode.DRIVING,
        description="Travel mode: driving, walking, bicycling, or transit"
    )
    waypoints: Optional[List[str]] = Field(
        None,
        description="List of intermediate stops",
        max_length=10
    )
    avoid: Optional[List[AvoidFeature]] = Field(
        None,
        description="Features to avoid: tolls, highways, ferries, indoor"
    )
    alternatives: bool = Field(
        default=False,
        description="Request alternative routes"
    )


class RouteStep(BaseModel):
    """Individual step in a route."""

    instruction: str = Field(..., description="Turn-by-turn instruction")
    distance: str = Field(..., description="Distance for this step (e.g., '0.5 mi')")
    duration: str = Field(..., description="Duration for this step (e.g., '2 mins')")
    travel_mode: str = Field(..., description="Travel mode for this step")


class Route(BaseModel):
    """Complete route with steps and metadata."""

    summary: str = Field(..., description="Route summary (main roads used)")
    distance: str = Field(..., description="Total distance (e.g., '5.2 mi')")
    duration: str = Field(..., description="Total duration (e.g., '15 mins')")
    duration_in_traffic: Optional[str] = Field(
        None,
        description="Duration considering traffic (driving only)"
    )
    steps: List[RouteStep] = Field(
        default_factory=list,
        description="Turn-by-turn directions"
    )
    start_address: str = Field(..., description="Resolved starting address")
    end_address: str = Field(..., description="Resolved ending address")
    google_maps_url: str = Field(..., description="Direct link to Google Maps directions")
    embed_url: str = Field(..., description="Embeddable directions map URL")


class DirectionsResponse(BaseResponse):
    """Response model for directions."""

    routes: List[Route] = Field(
        default_factory=list,
        description="List of route options"
    )
    llm_summary: str = Field(
        default="",
        description="LLM-friendly formatted summary of directions"
    )
