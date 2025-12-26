"""
Tests for Places API endpoints.
"""

import pytest
from unittest.mock import patch, MagicMock


class TestPlacesSearch:
    """Tests for place search endpoint."""

    def test_search_places_success(
        self,
        client,
        mock_google_maps_client,
        sample_place_result
    ):
        """Test successful place search."""
        # Mock the places method
        mock_google_maps_client.places.return_value = {
            "results": [sample_place_result]
        }

        response = client.post(
            "/api/v1/places/search",
            json={"query": "Italian restaurants in New York"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["total_results"] == 1
        assert len(data["places"]) == 1
        assert data["places"][0]["name"] == "Test Restaurant"
        assert "llm_summary" in data

    def test_search_places_with_location(
        self,
        client,
        mock_google_maps_client,
        sample_place_result
    ):
        """Test place search with location parameter."""
        mock_google_maps_client.places.return_value = {
            "results": [sample_place_result]
        }

        response = client.post(
            "/api/v1/places/search",
            json={
                "query": "coffee shops",
                "location": "40.7128,-74.0060",
                "radius": 1000
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_search_places_empty_query(self, client):
        """Test place search with empty query."""
        response = client.post(
            "/api/v1/places/search",
            json={"query": ""}
        )

        assert response.status_code == 422  # Validation error

    def test_search_places_no_results(self, client, mock_google_maps_client):
        """Test place search with no results."""
        mock_google_maps_client.places.return_value = {"results": []}

        response = client.post(
            "/api/v1/places/search",
            json={"query": "xyznonexistent123"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["total_results"] == 0


class TestNearbySearch:
    """Tests for nearby search endpoint."""

    def test_nearby_search_success(
        self,
        client,
        mock_google_maps_client,
        sample_place_result
    ):
        """Test successful nearby search."""
        mock_google_maps_client.places_nearby.return_value = {
            "results": [sample_place_result]
        }

        response = client.post(
            "/api/v1/places/nearby",
            json={
                "location": "40.7128,-74.0060",
                "radius": 5000,
                "type": "restaurant"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["places"]) == 1

    def test_nearby_search_missing_location(self, client):
        """Test nearby search without location."""
        response = client.post(
            "/api/v1/places/nearby",
            json={"radius": 5000}
        )

        assert response.status_code == 422  # Validation error


class TestPlaceDetails:
    """Tests for place details endpoint."""

    def test_get_place_details_success(
        self,
        client,
        mock_google_maps_client,
        sample_place_result
    ):
        """Test getting place details."""
        mock_google_maps_client.place.return_value = {
            "result": sample_place_result
        }

        response = client.get("/api/v1/places/ChIJN1t_tDeuEmsRUsoyG83frY4")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["place"]["name"] == "Test Restaurant"

    def test_get_place_details_not_found(self, client, mock_google_maps_client):
        """Test getting details for non-existent place."""
        mock_google_maps_client.place.return_value = {"result": {}}

        response = client.get("/api/v1/places/invalid_place_id")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
