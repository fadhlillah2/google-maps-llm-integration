"""
Health check endpoints for monitoring.
"""

from fastapi import APIRouter, Response
from pydantic import BaseModel
from typing import Dict
import logging

from backend.config import get_settings

router = APIRouter()
logger = logging.getLogger(__name__)


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    version: str
    service: str


class ReadinessResponse(BaseModel):
    """Readiness check response model."""
    status: str
    checks: Dict[str, str]


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Basic health check endpoint"
)
async def health_check() -> HealthResponse:
    """
    Basic health check endpoint.
    Returns service status and version.
    """
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        service="google-maps-llm-api"
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Readiness Check",
    description="Check if the service is ready to handle requests"
)
async def readiness_check() -> ReadinessResponse:
    """
    Readiness check endpoint.
    Verifies that all dependencies are available.
    """
    checks = {}

    # Check if settings are loaded
    try:
        settings = get_settings()
        if settings.google_maps_api_key:
            checks["config"] = "ok"
        else:
            checks["config"] = "missing_api_key"
    except Exception as e:
        logger.error(f"Config check failed: {e}")
        checks["config"] = "error"

    # Overall status
    all_ok = all(v == "ok" for v in checks.values())

    return ReadinessResponse(
        status="ready" if all_ok else "degraded",
        checks=checks
    )


@router.get(
    "/ping",
    summary="Ping",
    description="Simple ping endpoint"
)
async def ping() -> Dict[str, str]:
    """Simple ping endpoint for load balancer checks."""
    return {"ping": "pong"}
