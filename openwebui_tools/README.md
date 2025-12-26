# Open WebUI Tools for Google Maps Integration

This directory contains custom tools for Open WebUI that integrate with the FastAPI backend to provide Google Maps functionality to your LLM.

## Available Tools

### 1. Google Maps Places Search (`google_maps_places.py`)

Search for places, restaurants, attractions, and more.

**Functions:**
- `search_places(query, location?)` - Text-based place search
- `get_place_details(place_id)` - Get detailed place information
- `search_nearby(location, place_type?, keyword?, radius?)` - Find places near coordinates

**Example Prompts:**
- "Find Italian restaurants in Manhattan"
- "What are the best coffee shops near Times Square?"
- "Show me museums in Paris"

### 2. Google Maps Directions (`google_maps_directions.py`)

Get directions between locations with multiple travel modes.

**Functions:**
- `get_directions(origin, destination, mode?)` - Get full directions
- `get_walking_directions(origin, destination)` - Walking-specific directions
- `get_transit_directions(origin, destination)` - Public transit directions
- `get_distance(origin, destination, mode?)` - Quick distance/time lookup

**Example Prompts:**
- "How do I get from Central Park to Times Square?"
- "Give me walking directions from the Empire State Building to Grand Central"
- "What's the distance from LAX to Santa Monica?"

## Installation

### Prerequisites

1. **FastAPI Backend Running**
   ```bash
   cd google-maps-llm-integration
   uvicorn backend.main:app --reload --port 8000
   ```

2. **Open WebUI Running**
   ```bash
   open-webui serve
   # Or via Docker
   ```

### Installing Tools

1. Open your Open WebUI instance (default: http://localhost:8080)

2. Navigate to **Workspace** > **Tools**

3. Click the **+** button to create a new tool

4. **For Places Tool:**
   - Copy the entire contents of `google_maps_places.py`
   - Paste into the tool editor
   - Click **Save**

5. **For Directions Tool:**
   - Repeat the process with `google_maps_directions.py`

### Configuration

After installing each tool:

1. Click on the tool settings (gear icon)

2. **Configure Valves (Admin Settings):**
   - `BACKEND_URL`: URL of your FastAPI backend (default: `http://localhost:8000`)
   - `TIMEOUT`: Request timeout in seconds (default: 30)

3. **User Valves (Per-User Settings):**
   - Places Tool:
     - `show_detailed_results`: Show full details (default: true)
     - `max_results`: Max places to show (default: 5)
   - Directions Tool:
     - `default_travel_mode`: Default mode (driving/walking/bicycling/transit)
     - `show_alternative_routes`: Show alternate routes (default: true)

### Enabling Tools for Models

1. Go to **Workspace** > **Models**
2. Select or create a model configuration
3. In the **Tools** section, enable:
   - "Google Maps Places Search"
   - "Google Maps Directions"

## Usage Examples

Once configured, you can ask your LLM questions like:

```
User: Find me the best pizza places near Times Square
Assistant: [Uses search_places tool]
Here are the top pizza places near Times Square:
1. Joe's Pizza - ★★★★★ (4.5/5)
   Address: 7 Carmine St, New York, NY
   [View on Google Maps](https://...)
...

User: How do I get to Joe's Pizza from Penn Station?
Assistant: [Uses get_directions tool]
## Driving Directions
From: Penn Station, New York
To: Joe's Pizza, 7 Carmine St

Distance: 0.8 miles
Duration: 5 minutes

1. Head south on 7th Ave (0.3 mi)
2. Turn right onto W 4th St (0.2 mi)
...

[Open in Google Maps](https://...)
```

## Troubleshooting

### "Cannot connect to backend server"
- Ensure the FastAPI backend is running on the configured URL
- Check firewall settings if running on different machines
- Verify the `BACKEND_URL` valve is correctly configured

### "Rate limit exceeded"
- Wait a few moments before making more requests
- The default limit is 30 requests per minute

### Tool not appearing in chat
- Ensure the tool is enabled for your model configuration
- Check that the model supports function calling
- Try refreshing the Open WebUI page

### Empty or no results
- Verify your Google Maps API key is configured in the backend `.env` file
- Check the backend logs for any API errors
- Ensure the Places API and Directions API are enabled in Google Cloud Console

## Development

To modify these tools:

1. Edit the Python files in this directory
2. Copy the updated content to Open WebUI
3. Save and test

For local development, you can also mount this directory as a volume in Docker.
