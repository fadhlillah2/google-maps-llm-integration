"""
Google Maps API client wrapper.
Handles all interactions with Google Maps APIs with proper error handling.
"""

import googlemaps
from typing import Optional, List, Dict, Any
import logging

from backend.config import get_settings

logger = logging.getLogger(__name__)


class GoogleMapsService:
    """Service wrapper for Google Maps API interactions."""

    def __init__(self):
        """Initialize Google Maps client with API key from settings."""
        settings = get_settings()
        self.client = googlemaps.Client(key=settings.google_maps_api_key)
        logger.info("GoogleMapsService initialized")

    def text_search(
        self,
        query: str,
        location: Optional[str] = None,
        radius: int = 5000,
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Perform text-based place search.

        Args:
            query: Search query text
            location: Optional center point as "lat,lng"
            radius: Search radius in meters
            language: Language code for results

        Returns:
            Dictionary with success status and results
        """
        try:
            params = {"query": query, "language": language}

            if location:
                try:
                    lat, lng = map(float, location.split(","))
                    params["location"] = (lat, lng)
                    params["radius"] = radius
                except ValueError:
                    logger.warning(f"Invalid location format: {location}")

            result = self.client.places(**params)
            results = result.get("results", [])

            logger.info(f"Text search for '{query}' returned {len(results)} results")
            return {"success": True, "results": results}

        except googlemaps.exceptions.ApiError as e:
            logger.error(f"Google Maps API error: {e}")
            return {"success": False, "error": str(e), "results": []}
        except Exception as e:
            logger.error(f"Text search error: {e}")
            return {"success": False, "error": str(e), "results": []}

    def nearby_search(
        self,
        location: str,
        radius: int,
        place_type: Optional[str] = None,
        keyword: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Perform nearby place search.

        Args:
            location: Center point as "lat,lng"
            radius: Search radius in meters
            place_type: Optional place type filter
            keyword: Optional keyword filter

        Returns:
            Dictionary with success status and results
        """
        try:
            lat, lng = map(float, location.split(","))

            params = {
                "location": (lat, lng),
                "radius": radius
            }
            if place_type:
                params["type"] = place_type
            if keyword:
                params["keyword"] = keyword

            result = self.client.places_nearby(**params)
            results = result.get("results", [])

            logger.info(f"Nearby search at {location} returned {len(results)} results")
            return {"success": True, "results": results}

        except ValueError:
            error = f"Invalid location format: {location}"
            logger.error(error)
            return {"success": False, "error": error, "results": []}
        except googlemaps.exceptions.ApiError as e:
            logger.error(f"Google Maps API error: {e}")
            return {"success": False, "error": str(e), "results": []}
        except Exception as e:
            logger.error(f"Nearby search error: {e}")
            return {"success": False, "error": str(e), "results": []}

    def get_place_details(self, place_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific place.

        Args:
            place_id: Google Maps place ID

        Returns:
            Dictionary with success status and place details
        """
        try:
            result = self.client.place(
                place_id=place_id,
                fields=[
                    "place_id",
                    "name",
                    "formatted_address",
                    "geometry",
                    "rating",
                    "user_ratings_total",
                    "price_level",
                    "types",
                    "opening_hours",
                    "formatted_phone_number",
                    "website",
                    "url"
                ]
            )

            place = result.get("result", {})
            logger.info(f"Retrieved details for place: {place.get('name', place_id)}")
            return {"success": True, "result": place}

        except googlemaps.exceptions.ApiError as e:
            logger.error(f"Google Maps API error: {e}")
            return {"success": False, "error": str(e), "result": {}}
        except Exception as e:
            logger.error(f"Place details error: {e}")
            return {"success": False, "error": str(e), "result": {}}

    def get_directions(
        self,
        origin: str,
        destination: str,
        mode: str = "driving",
        waypoints: Optional[List[str]] = None,
        avoid: Optional[List[str]] = None,
        alternatives: bool = False
    ) -> Dict[str, Any]:
        """
        Get directions between locations.

        Args:
            origin: Starting location
            destination: Ending location
            mode: Travel mode (driving, walking, bicycling, transit)
            waypoints: Optional list of intermediate stops
            avoid: Optional list of features to avoid
            alternatives: Whether to request alternative routes

        Returns:
            Dictionary with success status and route information
        """
        try:
            params = {
                "origin": origin,
                "destination": destination,
                "mode": mode,
                "alternatives": alternatives
            }
            if waypoints:
                params["waypoints"] = waypoints
            if avoid:
                params["avoid"] = avoid

            result = self.client.directions(**params)

            logger.info(
                f"Directions from '{origin}' to '{destination}' "
                f"({mode}) returned {len(result)} route(s)"
            )
            return {"success": True, "routes": result}

        except googlemaps.exceptions.ApiError as e:
            logger.error(f"Google Maps API error: {e}")
            return {"success": False, "error": str(e), "routes": []}
        except Exception as e:
            logger.error(f"Directions error: {e}")
            return {"success": False, "error": str(e), "routes": []}

    def geocode(self, address: str) -> Dict[str, Any]:
        """
        Convert address to coordinates.

        Args:
            address: Address to geocode

        Returns:
            Dictionary with success status and geocoding results
        """
        try:
            result = self.client.geocode(address)
            logger.info(f"Geocoded '{address}': {len(result)} result(s)")
            return {"success": True, "results": result}

        except googlemaps.exceptions.ApiError as e:
            logger.error(f"Google Maps API error: {e}")
            return {"success": False, "error": str(e), "results": []}
        except Exception as e:
            logger.error(f"Geocoding error: {e}")
            return {"success": False, "error": str(e), "results": []}
