"""
URL generator for Google Maps links and embeddable URLs.
"""

from urllib.parse import quote, urlencode


class URLGenerator:
    """Generate various Google Maps URLs for places and directions."""

    BASE_MAPS_URL = "https://www.google.com/maps"
    EMBED_BASE_URL = "https://www.google.com/maps/embed/v1"

    def generate_place_url(self, place_id: str) -> str:
        """
        Generate Google Maps URL for a place.

        Args:
            place_id: Google Maps place ID

        Returns:
            Direct link to the place on Google Maps
        """
        return f"{self.BASE_MAPS_URL}/place/?q=place_id:{place_id}"

    def generate_place_url_by_name(self, name: str, lat: float, lng: float) -> str:
        """
        Generate Google Maps URL using place name and coordinates.

        Args:
            name: Place name
            lat: Latitude
            lng: Longitude

        Returns:
            Direct link to the place on Google Maps
        """
        encoded_name = quote(name)
        return f"{self.BASE_MAPS_URL}/search/?api=1&query={encoded_name}&query_place_id={lat},{lng}"

    def generate_search_url(
        self,
        query: str,
        lat: float = None,
        lng: float = None
    ) -> str:
        """
        Generate Google Maps search URL.

        Args:
            query: Search query
            lat: Optional center latitude
            lng: Optional center longitude

        Returns:
            Google Maps search URL
        """
        encoded_query = quote(query)
        url = f"{self.BASE_MAPS_URL}/search/?api=1&query={encoded_query}"
        if lat is not None and lng is not None:
            url += f"&center={lat},{lng}"
        return url

    def generate_directions_url(
        self,
        origin: str,
        destination: str,
        mode: str = "driving"
    ) -> str:
        """
        Generate Google Maps directions URL.

        Args:
            origin: Starting location
            destination: Ending location
            mode: Travel mode

        Returns:
            Google Maps directions URL
        """
        params = {
            "api": "1",
            "origin": origin,
            "destination": destination,
            "travelmode": mode
        }
        return f"{self.BASE_MAPS_URL}/dir/?{urlencode(params)}"

    def generate_directions_url_with_waypoints(
        self,
        origin: str,
        destination: str,
        waypoints: list,
        mode: str = "driving"
    ) -> str:
        """
        Generate Google Maps directions URL with waypoints.

        Args:
            origin: Starting location
            destination: Ending location
            waypoints: List of intermediate stops
            mode: Travel mode

        Returns:
            Google Maps directions URL with waypoints
        """
        params = {
            "api": "1",
            "origin": origin,
            "destination": destination,
            "travelmode": mode,
            "waypoints": "|".join(waypoints)
        }
        return f"{self.BASE_MAPS_URL}/dir/?{urlencode(params)}"

    def generate_embed_url(
        self,
        lat: float,
        lng: float,
        zoom: int = 15
    ) -> str:
        """
        Generate embeddable map URL for a location.

        Note: This URL requires an API key to be used in iframe.
        For display purposes, we generate the URL template.

        Args:
            lat: Latitude
            lng: Longitude
            zoom: Zoom level (1-21)

        Returns:
            Embeddable map URL (requires API key for actual embedding)
        """
        return f"{self.EMBED_BASE_URL}/view?center={lat},{lng}&zoom={zoom}&key=API_KEY"

    def generate_place_embed_url(self, place_id: str) -> str:
        """
        Generate embeddable map URL for a specific place.

        Args:
            place_id: Google Maps place ID

        Returns:
            Embeddable place map URL
        """
        return f"{self.EMBED_BASE_URL}/place?q=place_id:{place_id}&key=API_KEY"

    def generate_directions_embed_url(
        self,
        origin: str,
        destination: str,
        mode: str = "driving"
    ) -> str:
        """
        Generate embeddable directions map URL.

        Args:
            origin: Starting location
            destination: Ending location
            mode: Travel mode

        Returns:
            Embeddable directions map URL
        """
        origin_encoded = quote(origin)
        dest_encoded = quote(destination)
        return (
            f"{self.EMBED_BASE_URL}/directions?"
            f"origin={origin_encoded}&destination={dest_encoded}&mode={mode}&key=API_KEY"
        )

    def generate_static_map_url(
        self,
        lat: float,
        lng: float,
        zoom: int = 15,
        size: str = "400x300",
        marker: bool = True
    ) -> str:
        """
        Generate static map image URL.

        Note: Requires API key for actual use.

        Args:
            lat: Latitude
            lng: Longitude
            zoom: Zoom level
            size: Image size (WxH)
            marker: Whether to show a marker

        Returns:
            Static map image URL
        """
        base = "https://maps.googleapis.com/maps/api/staticmap"
        params = {
            "center": f"{lat},{lng}",
            "zoom": str(zoom),
            "size": size,
            "key": "API_KEY"
        }
        if marker:
            params["markers"] = f"{lat},{lng}"

        return f"{base}?{urlencode(params)}"
