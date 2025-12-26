"""
title: Google Maps Places Search
author: Google Maps LLM Integration
author_url: https://github.com/fadhlillah2/google-maps-llm-integration
description: Search for places, restaurants, attractions, and more using Google Maps. Get ratings, addresses, and direct links to view locations.
required_open_webui_version: 0.4.0
requirements: httpx
version: 1.0.0
licence: MIT
"""

from pydantic import BaseModel, Field
import httpx
from typing import Optional


class Tools:
    """Google Maps Places Search Tools for Open WebUI."""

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
        show_detailed_results: bool = Field(
            default=True,
            description="Show detailed information including ratings and hours"
        )
        max_results: int = Field(
            default=5,
            ge=1,
            le=10,
            description="Maximum number of results to display"
        )

    def __init__(self):
        """Initialize the tool with default valves."""
        self.valves = self.Valves()
        self.citation = True

    async def search_places(
        self,
        query: str,
        location: Optional[str] = None,
        __event_emitter__=None
    ) -> str:
        """
        Search for places using Google Maps.

        Use this tool when the user asks about finding places, restaurants,
        attractions, stores, or any location-based queries.

        :param query: Search query describing what to find (e.g., "Italian restaurants in Manhattan", "coffee shops near Central Park", "museums in Paris")
        :param location: Optional center location as "latitude,longitude" (e.g., "40.7829,-73.9654"). If not provided, the search will be general.
        :return: A formatted list of places with names, addresses, ratings, and Google Maps links
        """
        # Emit searching status
        if __event_emitter__:
            await __event_emitter__({
                "type": "status",
                "data": {
                    "description": f"Searching for: {query}...",
                    "done": False
                }
            })

        try:
            # Build request payload
            payload = {"query": query}
            if location:
                payload["location"] = location

            # Make request to backend
            async with httpx.AsyncClient(timeout=self.valves.TIMEOUT) as client:
                response = await client.post(
                    f"{self.valves.BACKEND_URL}/api/v1/places/search",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()

            # Emit completion status
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {
                        "description": f"Found {data.get('total_results', 0)} places",
                        "done": True
                    }
                })

            # Return the LLM-formatted summary
            if data.get("success"):
                return data.get("llm_summary", "No results found.")
            else:
                return f"Search failed: {data.get('message', 'Unknown error')}"

        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error {e.response.status_code}"
            if e.response.status_code == 429:
                error_msg = "Rate limit exceeded. Please wait a moment before searching again."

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
            error_msg = f"Error searching places: {str(e)}"
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": error_msg, "done": True}
                })
            return error_msg

    async def get_place_details(
        self,
        place_id: str,
        __event_emitter__=None
    ) -> str:
        """
        Get detailed information about a specific place.

        Use this tool when the user wants more details about a specific place,
        such as opening hours, phone number, website, or full address.

        :param place_id: The Google Maps place ID (obtained from search results)
        :return: Detailed information including address, hours, contact info, ratings, and links
        """
        if __event_emitter__:
            await __event_emitter__({
                "type": "status",
                "data": {
                    "description": "Fetching place details...",
                    "done": False
                }
            })

        try:
            async with httpx.AsyncClient(timeout=self.valves.TIMEOUT) as client:
                response = await client.get(
                    f"{self.valves.BACKEND_URL}/api/v1/places/{place_id}"
                )
                response.raise_for_status()
                data = response.json()

            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {
                        "description": "Details retrieved!",
                        "done": True
                    }
                })

            if data.get("success"):
                return data.get("llm_summary", "No details available.")
            else:
                return f"Failed to get details: {data.get('message', 'Unknown error')}"

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                return "Rate limit exceeded. Please wait a moment."
            return f"HTTP error: {e.response.status_code}"

        except Exception as e:
            error_msg = f"Error getting place details: {str(e)}"
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": error_msg, "done": True}
                })
            return error_msg

    async def search_nearby(
        self,
        location: str,
        place_type: Optional[str] = None,
        keyword: Optional[str] = None,
        radius: int = 5000,
        __event_emitter__=None
    ) -> str:
        """
        Search for places near a specific location.

        Use this tool when the user wants to find places near specific coordinates
        or a known location.

        :param location: Center point as "latitude,longitude" (e.g., "40.7829,-73.9654")
        :param place_type: Type of place to search for (e.g., "restaurant", "cafe", "museum", "hospital")
        :param keyword: Additional keyword to filter results
        :param radius: Search radius in meters (default 5000, max 50000)
        :return: A list of nearby places with details and Google Maps links
        """
        if __event_emitter__:
            search_desc = f"near {location}"
            if place_type:
                search_desc = f"{place_type}s {search_desc}"
            await __event_emitter__({
                "type": "status",
                "data": {
                    "description": f"Searching {search_desc}...",
                    "done": False
                }
            })

        try:
            payload = {
                "location": location,
                "radius": min(radius, 50000)
            }
            if place_type:
                payload["type"] = place_type
            if keyword:
                payload["keyword"] = keyword

            async with httpx.AsyncClient(timeout=self.valves.TIMEOUT) as client:
                response = await client.post(
                    f"{self.valves.BACKEND_URL}/api/v1/places/nearby",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()

            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {
                        "description": f"Found {data.get('total_results', 0)} nearby places",
                        "done": True
                    }
                })

            if data.get("success"):
                return data.get("llm_summary", "No nearby places found.")
            else:
                return f"Search failed: {data.get('message', 'Unknown error')}"

        except Exception as e:
            error_msg = f"Error searching nearby places: {str(e)}"
            if __event_emitter__:
                await __event_emitter__({
                    "type": "status",
                    "data": {"description": error_msg, "done": True}
                })
            return error_msg
