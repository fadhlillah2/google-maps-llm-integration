"""
Pydantic models for Google Maps Places API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from backend.models.common import Location, BaseResponse


class PlaceSearchRequest(BaseModel):
    """Request model for text-based place search."""

    query: str = Field(
        ...,
        description="Search query text (e.g., 'Italian restaurants near Central Park')",
        min_length=1,
        max_length=500
    )
    location: Optional[str] = Field(
        None,
        description="Center point as 'latitude,longitude' (e.g., '40.7829,-73.9654')"
    )
    radius: Optional[int] = Field(
        5000,
        ge=1,
        le=50000,
        description="Search radius in meters (1-50000)"
    )
    language: Optional[str] = Field(
        "en",
        description="Language code for results (e.g., 'en', 'es', 'fr')"
    )


class NearbySearchRequest(BaseModel):
    """Request model for location-based nearby search."""

    location: str = Field(
        ...,
        description="Center point as 'latitude,longitude' (e.g., '40.7829,-73.9654')"
    )
    radius: int = Field(
        5000,
        ge=1,
        le=50000,
        description="Search radius in meters (1-50000)"
    )
    type: Optional[str] = Field(
        None,
        description="Place type filter (e.g., 'restaurant', 'cafe', 'museum')"
    )
    keyword: Optional[str] = Field(
        None,
        description="Keyword to filter results"
    )


class PlaceResult(BaseModel):
    """Individual place result."""

    place_id: str = Field(..., description="Unique Google Maps place ID")
    name: str = Field(..., description="Place name")
    address: str = Field(..., description="Formatted address")
    rating: Optional[float] = Field(None, ge=0, le=5, description="Average rating (0-5)")
    user_ratings_total: Optional[int] = Field(None, ge=0, description="Total number of ratings")
    price_level: Optional[int] = Field(None, ge=0, le=4, description="Price level (0-4, $ to $$$$)")
    types: List[str] = Field(default_factory=list, description="Place type categories")
    location: Location = Field(..., description="Geographic coordinates")
    is_open: Optional[bool] = Field(None, description="Whether the place is currently open")
    google_maps_url: str = Field(..., description="Direct link to Google Maps")
    embed_url: str = Field(..., description="Embeddable map URL")


class PlaceSearchResponse(BaseResponse):
    """Response model for place search results."""

    places: List[PlaceResult] = Field(
        default_factory=list,
        description="List of matching places"
    )
    total_results: int = Field(
        default=0,
        description="Total number of results found"
    )
    llm_summary: str = Field(
        default="",
        description="LLM-friendly formatted summary of results"
    )


class PlaceDetails(BaseModel):
    """Detailed place information."""

    place_id: str = Field(..., description="Unique Google Maps place ID")
    name: str = Field(..., description="Place name")
    address: str = Field(..., description="Formatted address")
    phone: Optional[str] = Field(None, description="Phone number")
    website: Optional[str] = Field(None, description="Website URL")
    rating: Optional[float] = Field(None, description="Average rating")
    user_ratings_total: Optional[int] = Field(None, description="Total ratings count")
    price_level: Optional[int] = Field(None, description="Price level (0-4)")
    types: List[str] = Field(default_factory=list, description="Place categories")
    location: Location = Field(..., description="Geographic coordinates")
    opening_hours: Optional[List[str]] = Field(None, description="Opening hours by day")
    is_open: Optional[bool] = Field(None, description="Currently open status")
    google_maps_url: str = Field(..., description="Direct link to Google Maps")
    embed_url: str = Field(..., description="Embeddable map URL")


class PlaceDetailsResponse(BaseResponse):
    """Response model for place details."""

    place: Optional[PlaceDetails] = Field(None, description="Detailed place information")
    llm_summary: str = Field(default="", description="LLM-friendly formatted summary")
