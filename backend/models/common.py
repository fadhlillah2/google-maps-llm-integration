"""
Common/shared Pydantic models used across the application.
"""

from pydantic import BaseModel, Field
from typing import Optional


class Location(BaseModel):
    """Geographic location with latitude and longitude."""

    lat: float = Field(..., description="Latitude")
    lng: float = Field(..., description="Longitude")


class BaseResponse(BaseModel):
    """Base response model with common fields."""

    success: bool = Field(..., description="Whether the request was successful")
    message: str = Field(..., description="Human-readable status message")


class ErrorResponse(BaseModel):
    """Error response model."""

    success: bool = Field(default=False, description="Always false for errors")
    message: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code for debugging")


class RateLimitStatus(BaseModel):
    """Rate limit status response."""

    remaining: int = Field(..., description="Remaining requests in current window")
    limit: int = Field(..., description="Total allowed requests per window")
    reset_at: Optional[str] = Field(None, description="When the rate limit resets")
