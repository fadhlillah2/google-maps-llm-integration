"""
Tests for Directions API endpoints.
"""

import pytest
from unittest.mock import patch


class TestDirections:
    """Tests for directions endpoint."""

    def test_get_directions_success(
        self,
        client,
        mock_google_maps_client,
        sample_directions_result
    ):
        """Test successful directions request."""
        mock_google_maps_client.directions.return_value = sample_directions_result

        response = client.post(
            "/api/v1/directions",
            json={
                "origin": "Times Square, New York",
                "destination": "Central Park, New York",
                "mode": "driving"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["routes"]) == 1
        assert data["routes"][0]["distance"] == "5.2 mi"
        assert data["routes"][0]["duration"] == "15 mins"
        assert "llm_summary" in data

    def test_get_directions_walking(
        self,
        client,
        mock_google_maps_client,
        sample_directions_result
    ):
        """Test walking directions."""
        mock_google_maps_client.directions.return_value = sample_directions_result

        response = client.post(
            "/api/v1/directions",
            json={
                "origin": "Empire State Building",
                "destination": "Grand Central Station",
                "mode": "walking"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_get_directions_transit(
        self,
        client,
        mock_google_maps_client,
        sample_directions_result
    ):
        """Test transit directions."""
        mock_google_maps_client.directions.return_value = sample_directions_result

        response = client.post(
            "/api/v1/directions",
            json={
                "origin": "JFK Airport",
                "destination": "Manhattan",
                "mode": "transit"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_get_directions_with_waypoints(
        self,
        client,
        mock_google_maps_client,
        sample_directions_result
    ):
        """Test directions with waypoints."""
        mock_google_maps_client.directions.return_value = sample_directions_result

        response = client.post(
            "/api/v1/directions",
            json={
                "origin": "Location A",
                "destination": "Location C",
                "mode": "driving",
                "waypoints": ["Location B"]
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_get_directions_no_route(self, client, mock_google_maps_client):
        """Test directions when no route is found."""
        mock_google_maps_client.directions.return_value = []

        response = client.post(
            "/api/v1/directions",
            json={
                "origin": "Middle of Pacific Ocean",
                "destination": "Moon"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert "No route found" in data["message"]

    def test_get_directions_missing_origin(self, client):
        """Test directions without origin."""
        response = client.post(
            "/api/v1/directions",
            json={"destination": "Some Place"}
        )

        assert response.status_code == 422  # Validation error

    def test_get_directions_missing_destination(self, client):
        """Test directions without destination."""
        response = client.post(
            "/api/v1/directions",
            json={"origin": "Some Place"}
        )

        assert response.status_code == 422  # Validation error

    def test_get_directions_with_alternatives(
        self,
        client,
        mock_google_maps_client,
        sample_directions_result
    ):
        """Test directions with alternative routes."""
        # Add a second route
        alt_route = sample_directions_result[0].copy()
        alt_route["summary"] = "US-1 N"
        mock_google_maps_client.directions.return_value = [
            sample_directions_result[0],
            alt_route
        ]

        response = client.post(
            "/api/v1/directions",
            json={
                "origin": "Start",
                "destination": "End",
                "alternatives": True
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["routes"]) == 2
