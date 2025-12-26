"""
title: Google Maps Directions
author: Google Maps LLM Integration
author_url: https://github.com/fadhlillah2/google-maps-llm-integration
description: Get directions between locations with distance, duration, and turn-by-turn navigation. Supports driving, walking, bicycling, and transit modes.
required_open_webui_version: 0.4.0
requirements: httpx
version: 1.0.0
licence: MIT
"""

from pydantic import BaseModel, Field
import httpx
from typing import Optional, Literal


class Tools:
    """Google Maps Directions Tools for Open WebUI."""

    class Valves(BaseModel):
        """Admin-configurable settings."""
        BACKEND_URL: str = Field(
            default="http://localhost:8000",
            description="URL of the FastAPI backend server"
        )
        TIMEOUT: int = Field(
            default=30,
            description="Request timeout in seconds"
        )

    class UserValves(BaseModel):
        """User-configurable settings."""
        default_travel_mode: Literal["driving", "walking", "bicycling", "transit"] = Field(
            default="driving",
            description="Default travel mode when not specified"
        )
        show_alternative_routes: bool = Field(
            default=True,
            description="Show alternative routes when available"
        )

    def __init__(self):
        """Initialize the tool with default valves."""
        self.valves = self.Valves()
        self.citation = True

    async def get_directions(
        self,
        origin: str,
        destination: str,
        mode: Optional[str] = None,
        __user__: dict = None,
        __event_emitter__=None
    ) -> str:
        """
        Get directions between two locations.

        Use this tool when the user asks for directions, routes, how to get
        somewhere, travel time, or distance between places.

        :param origin: Starting location (can be an address, place name, or "latitude,longitude")
        :param destination: Ending location (can be an address, place name, or "latitude,longitude")
        :param mode: Travel mode - "driving", "walking", "bicycling", or "transit". If not specified, uses user's default.
        :return: Turn-by-turn directions with total distance, duration, and a link to view on Google Maps
        """
        # Determine travel mode
        if mode is None:
            if __user__ and "valves" in __user__:
                mode = __user__["valves"].get("default_travel_mode", "driving")
            else:
                mode = "driving"

        # Validate mode
        valid_modes = ["driving", "walking", "bicycling", "transit"]
        if mode.lower() not in valid_modes:
            mode = "driving"

        mode_display = mode.replace("_", " ").title()

        if __event_emitter__:
            await __event_emitter__({
                "type": "status",
                "data": {
                    "description": f"Getting {mode_display.lower()} directions...",
                    "done": False
                }
            })

        try:
            # Build request payload
            payload = {
                "origin": origin,
                "destination": destination,
                "mode": mode.lower(),
                "alternatives": True
            }

            # Make request to backend
            async with httpx.AsyncClient(timeout=self.valves.TIMEOUT) as client:
                response = await client.post(
                    f"{self.valves.BACKEND_URL}/api/v1/directions",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()

            # Emit completion status
            if __event_emitter__:
                route_count = len(data.get("routes", []))
                await __event_emitter__({
                    "type": "status",
                    "data": {
                        "description": f"Found {route_count} route(s)",
                        "done": True
                    }
                })

            # Return the LLM-formatted summary
            if data.get("success"):
                return data.get("llm_summary", "No route found.")
            else:
                return f"Failed to get directions: {data.get('message', 'Unknown error')}"

        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error {e.response.status_code}"
            if e.response.status_code == 429:
                error_msg = "Rate limit exceeded. Please wait a moment before requesting directions."

            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": error_msg, "done": True}
                })
            return error_msg

        except httpx.ConnectError:
            error_msg = "Cannot connect to the backend server. Please ensure it's running."
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": error_msg, "done": True}
                })
            return error_msg

        except Exception as e:
            error_msg = f"Error getting directions: {str(e)}"
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": error_msg, "done": True}
                })
            return error_msg

    async def get_walking_directions(
        self,
        origin: str,
        destination: str,
        __event_emitter__=None
    ) -> str:
        """
        Get walking directions between two locations.

        Use this tool when the user specifically asks for walking directions
        or wants to know how to walk somewhere.

        :param origin: Starting location (address, place name, or coordinates)
        :param destination: Ending location (address, place name, or coordinates)
        :return: Walking directions with distance, estimated time, and Google Maps link
        """
        return await self.get_directions(
            origin=origin,
            destination=destination,
            mode="walking",
            __event_emitter__=__event_emitter__
        )

    async def get_transit_directions(
        self,
        origin: str,
        destination: str,
        __event_emitter__=None
    ) -> str:
        """
        Get public transit directions between two locations.

        Use this tool when the user asks about public transportation, buses,
        trains, subways, or wants to use public transit.

        :param origin: Starting location (address, place name, or coordinates)
        :param destination: Ending location (address, place name, or coordinates)
        :return: Transit directions including bus/train routes, transfers, and timing
        """
        return await self.get_directions(
            origin=origin,
            destination=destination,
            mode="transit",
            __event_emitter__=__event_emitter__
        )

    async def get_distance(
        self,
        origin: str,
        destination: str,
        mode: str = "driving",
        __event_emitter__=None
    ) -> str:
        """
        Get the distance and travel time between two locations.

        Use this tool when the user asks specifically about distance or
        travel time without needing full turn-by-turn directions.

        :param origin: Starting location
        :param destination: Ending location
        :param mode: Travel mode (driving, walking, bicycling, transit)
        :return: Distance and estimated travel time
        """
        if __event_emitter__:
            await __event_emitter__({
                "type": "status",
                "data": {
                    "description": "Calculating distance...",
                    "done": False
                }
            })

        try:
            payload = {
                "origin": origin,
                "destination": destination,
                "mode": mode.lower(),
                "alternatives": False
            }

            async with httpx.AsyncClient(timeout=self.valves.TIMEOUT) as client:
                response = await client.post(
                    f"{self.valves.BACKEND_URL}/api/v1/directions",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()

            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": "Distance calculated!", "done": True}
                })

            if data.get("success") and data.get("routes"):
                route = data["routes"][0]
                mode_display = mode.replace("_", " ").title()
                return (
                    f"## Distance from {origin} to {destination}\n\n"
                    f"**Mode:** {mode_display}\n"
                    f"**Distance:** {route['distance']}\n"
                    f"**Estimated Time:** {route['duration']}\n\n"
                    f"[View on Google Maps]({route['google_maps_url']})"
                )
            else:
                return f"Could not calculate distance: {data.get('message', 'Route not found')}"

        except Exception as e:
            return f"Error calculating distance: {str(e)}"
