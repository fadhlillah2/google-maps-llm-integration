"""
Response formatter for LLM-optimized output.
Transforms raw Google Maps API responses into structured, readable formats.
"""

import re
from typing import List, Dict, Any, Optional
from backend.services.url_generator import URLGenerator
from backend.models.places import PlaceResult, PlaceDetails
from backend.models.directions import Route, RouteStep
from backend.models.common import Location


class ResponseFormatter:
    """Format Google Maps API responses for LLM consumption."""

    def __init__(self):
        """Initialize formatter with URL generator."""
        self.url_generator = URLGenerator()

    def format_place_result(self, place: Dict[str, Any]) -> PlaceResult:
        """
        Format a raw place result into a PlaceResult model.

        Args:
            place: Raw place data from Google Maps API

        Returns:
            Formatted PlaceResult
        """
        location = place.get("geometry", {}).get("location", {})
        lat = location.get("lat", 0)
        lng = location.get("lng", 0)

        place_id = place.get("place_id", "")

        return PlaceResult(
            place_id=place_id,
            name=place.get("name", "Unknown"),
            address=place.get("formatted_address") or place.get("vicinity", "No address"),
            rating=place.get("rating"),
            user_ratings_total=place.get("user_ratings_total"),
            price_level=place.get("price_level"),
            types=place.get("types", []),
            location=Location(lat=lat, lng=lng),
            is_open=place.get("opening_hours", {}).get("open_now"),
            google_maps_url=self.url_generator.generate_place_url(place_id),
            embed_url=self.url_generator.generate_place_embed_url(place_id)
        )

    def format_place_details(self, place: Dict[str, Any]) -> PlaceDetails:
        """
        Format raw place details into a PlaceDetails model.

        Args:
            place: Raw place details from Google Maps API

        Returns:
            Formatted PlaceDetails
        """
        location = place.get("geometry", {}).get("location", {})
        lat = location.get("lat", 0)
        lng = location.get("lng", 0)

        place_id = place.get("place_id", "")

        # Extract opening hours
        opening_hours = None
        if "opening_hours" in place and "weekday_text" in place["opening_hours"]:
            opening_hours = place["opening_hours"]["weekday_text"]

        return PlaceDetails(
            place_id=place_id,
            name=place.get("name", "Unknown"),
            address=place.get("formatted_address", "No address"),
            phone=place.get("formatted_phone_number"),
            website=place.get("website"),
            rating=place.get("rating"),
            user_ratings_total=place.get("user_ratings_total"),
            price_level=place.get("price_level"),
            types=place.get("types", []),
            location=Location(lat=lat, lng=lng),
            opening_hours=opening_hours,
            is_open=place.get("opening_hours", {}).get("open_now"),
            google_maps_url=place.get("url") or self.url_generator.generate_place_url(place_id),
            embed_url=self.url_generator.generate_place_embed_url(place_id)
        )

    def generate_places_summary(
        self,
        places: List[PlaceResult],
        query: str,
        max_results: int = 5
    ) -> str:
        """
        Generate an LLM-friendly markdown summary of places.

        Args:
            places: List of formatted PlaceResult objects
            query: Original search query
            max_results: Maximum number of places to include

        Returns:
            Markdown-formatted summary
        """
        if not places:
            return f"No places found for: {query}"

        summary_parts = [
            f"## Found {len(places)} place(s) for \"{query}\"\n"
        ]

        for i, place in enumerate(places[:max_results], 1):
            # Rating display
            rating_str = ""
            if place.rating:
                stars = "★" * int(place.rating) + "☆" * (5 - int(place.rating))
                rating_str = f" {stars} ({place.rating}/5"
                if place.user_ratings_total:
                    rating_str += f", {place.user_ratings_total} reviews"
                rating_str += ")"

            # Price level display
            price_str = ""
            if place.price_level is not None:
                price_str = " " + "$" * (place.price_level + 1)

            # Open status
            status_str = ""
            if place.is_open is not None:
                status_str = " - Currently Open" if place.is_open else " - Currently Closed"

            summary_parts.append(
                f"### {i}. {place.name}{price_str}\n"
                f"**Address:** {place.address}\n"
                f"**Rating:**{rating_str}{status_str}\n"
                f"**[View on Google Maps]({place.google_maps_url})**\n"
            )

        return "\n".join(summary_parts)

    def generate_place_details_summary(self, place: PlaceDetails) -> str:
        """
        Generate an LLM-friendly summary for place details.

        Args:
            place: PlaceDetails object

        Returns:
            Markdown-formatted summary
        """
        summary_parts = [f"## {place.name}\n"]

        # Address
        summary_parts.append(f"**Address:** {place.address}\n")

        # Rating
        if place.rating:
            stars = "★" * int(place.rating) + "☆" * (5 - int(place.rating))
            rating_str = f"**Rating:** {stars} {place.rating}/5"
            if place.user_ratings_total:
                rating_str += f" ({place.user_ratings_total} reviews)"
            summary_parts.append(rating_str + "\n")

        # Price level
        if place.price_level is not None:
            price = "$" * (place.price_level + 1)
            summary_parts.append(f"**Price:** {price}\n")

        # Contact info
        if place.phone:
            summary_parts.append(f"**Phone:** {place.phone}\n")
        if place.website:
            summary_parts.append(f"**Website:** [{place.website}]({place.website})\n")

        # Open status
        if place.is_open is not None:
            status = "Currently Open" if place.is_open else "Currently Closed"
            summary_parts.append(f"**Status:** {status}\n")

        # Opening hours
        if place.opening_hours:
            summary_parts.append("\n**Opening Hours:**\n")
            for hours in place.opening_hours:
                summary_parts.append(f"- {hours}\n")

        # Categories
        if place.types:
            categories = ", ".join(place.types[:5]).replace("_", " ").title()
            summary_parts.append(f"\n**Categories:** {categories}\n")

        # Link
        summary_parts.append(f"\n**[View on Google Maps]({place.google_maps_url})**")

        return "\n".join(summary_parts)

    def format_route(self, route: Dict[str, Any], mode: str = "driving") -> Route:
        """
        Format a raw route into a Route model.

        Args:
            route: Raw route data from Google Maps API
            mode: Travel mode

        Returns:
            Formatted Route
        """
        leg = route.get("legs", [{}])[0]

        steps = []
        for step in leg.get("steps", []):
            # Clean HTML from instructions
            instruction = step.get("html_instructions", "")
            instruction = re.sub(r"<[^>]+>", "", instruction)

            steps.append(RouteStep(
                instruction=instruction,
                distance=step.get("distance", {}).get("text", ""),
                duration=step.get("duration", {}).get("text", ""),
                travel_mode=step.get("travel_mode", mode.upper())
            ))

        start_address = leg.get("start_address", "")
        end_address = leg.get("end_address", "")

        return Route(
            summary=route.get("summary", "Route"),
            distance=leg.get("distance", {}).get("text", "Unknown"),
            duration=leg.get("duration", {}).get("text", "Unknown"),
            duration_in_traffic=leg.get("duration_in_traffic", {}).get("text"),
            steps=steps,
            start_address=start_address,
            end_address=end_address,
            google_maps_url=self.url_generator.generate_directions_url(
                start_address, end_address, mode
            ),
            embed_url=self.url_generator.generate_directions_embed_url(
                start_address, end_address, mode
            )
        )

    def generate_directions_summary(
        self,
        routes: List[Route],
        origin: str,
        destination: str,
        mode: str = "driving"
    ) -> str:
        """
        Generate an LLM-friendly summary of directions.

        Args:
            routes: List of Route objects
            origin: Original origin input
            destination: Original destination input
            mode: Travel mode

        Returns:
            Markdown-formatted summary
        """
        if not routes:
            return f"No route found from {origin} to {destination}"

        route = routes[0]
        mode_display = mode.replace("_", " ").title()

        summary_parts = [
            f"## {mode_display} Directions\n",
            f"**From:** {route.start_address}\n",
            f"**To:** {route.end_address}\n",
            f"**Distance:** {route.distance}\n",
            f"**Duration:** {route.duration}"
        ]

        if route.duration_in_traffic:
            summary_parts.append(f" (with traffic: {route.duration_in_traffic})")
        summary_parts.append("\n")

        if route.summary:
            summary_parts.append(f"**Via:** {route.summary}\n")

        # Step-by-step directions (limit to first 10)
        summary_parts.append("\n### Turn-by-Turn Directions\n")
        for i, step in enumerate(route.steps[:10], 1):
            summary_parts.append(
                f"{i}. {step.instruction} ({step.distance}, {step.duration})\n"
            )

        if len(route.steps) > 10:
            summary_parts.append(f"\n*...and {len(route.steps) - 10} more steps*\n")

        # Alternative routes
        if len(routes) > 1:
            summary_parts.append("\n### Alternative Routes\n")
            for i, alt_route in enumerate(routes[1:3], 2):  # Show up to 2 alternatives
                summary_parts.append(
                    f"- **Route {i}** via {alt_route.summary}: "
                    f"{alt_route.distance}, {alt_route.duration}\n"
                )

        summary_parts.append(f"\n**[Open in Google Maps]({route.google_maps_url})**")

        return "\n".join(summary_parts)
