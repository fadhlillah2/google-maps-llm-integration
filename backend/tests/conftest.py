"""
Pytest configuration and fixtures for testing.
"""

import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def mock_settings():
    """Mock settings with test configuration."""
    with patch("backend.config.get_settings") as mock:
        settings = MagicMock()
        settings.google_maps_api_key = "test_api_key"
        settings.rate_limit_per_minute = 100
        settings.rate_limit_per_hour = 1000
        settings.allowed_origins_list = ["http://localhost:3000"]
        settings.debug = False
        settings.log_level = "INFO"
        mock.return_value = settings
        yield settings


@pytest.fixture
def mock_google_maps_client():
    """Mock Google Maps client."""
    with patch("backend.services.google_maps.googlemaps.Client") as mock:
        client = MagicMock()
        mock.return_value = client
        yield client


@pytest.fixture
def client(mock_settings, mock_google_maps_client):
    """Create test client with mocked dependencies."""
    from backend.main import app
    return TestClient(app)


@pytest.fixture
def sample_place_result():
    """Sample place result from Google Maps API."""
    return {
        "place_id": "ChIJN1t_tDeuEmsRUsoyG83frY4",
        "name": "Test Restaurant",
        "formatted_address": "123 Test St, New York, NY 10001",
        "geometry": {
            "location": {
                "lat": 40.7128,
                "lng": -74.0060
            }
        },
        "rating": 4.5,
        "user_ratings_total": 150,
        "price_level": 2,
        "types": ["restaurant", "food", "establishment"],
        "opening_hours": {
            "open_now": True
        }
    }


@pytest.fixture
def sample_directions_result():
    """Sample directions result from Google Maps API."""
    return [{
        "summary": "I-95 N",
        "legs": [{
            "distance": {"text": "5.2 mi", "value": 8369},
            "duration": {"text": "15 mins", "value": 900},
            "start_address": "123 Start St, New York, NY",
            "end_address": "456 End St, New York, NY",
            "steps": [
                {
                    "html_instructions": "Head <b>north</b> on Main St",
                    "distance": {"text": "0.5 mi", "value": 805},
                    "duration": {"text": "2 mins", "value": 120},
                    "travel_mode": "DRIVING"
                },
                {
                    "html_instructions": "Turn <b>right</b> onto Highway 1",
                    "distance": {"text": "4.7 mi", "value": 7564},
                    "duration": {"text": "13 mins", "value": 780},
                    "travel_mode": "DRIVING"
                }
            ]
        }]
    }]
