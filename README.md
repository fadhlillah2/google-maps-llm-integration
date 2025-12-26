# Google Maps LLM Integration

A complete solution for integrating Google Maps with local LLMs through Open WebUI. Search for places, get directions, and view locations - all through natural language conversations with your AI assistant.

## Features

- **Place Search**: Find restaurants, attractions, shops, and more using natural language
- **Directions**: Get turn-by-turn directions with multiple travel modes
- **Google Maps Links**: Direct links to view locations and directions on Google Maps
- **Rate Limiting**: Built-in protection against API abuse
- **LLM-Optimized Responses**: Responses formatted for clear, readable AI outputs

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│    Open WebUI   │────▶│  FastAPI Backend │────▶│  Google Maps API │
│   + Ollama LLM  │◀────│  (Rate Limited)  │◀────│                  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

1. User asks a location-related question in Open WebUI
2. Ollama LLM detects the intent and calls the appropriate tool
3. Tool makes a request to the FastAPI backend
4. Backend securely calls Google Maps API
5. Formatted response returned to user with clickable links

## Quick Start

### Prerequisites

- Python 3.11+
- [Ollama](https://ollama.ai) installed
- Google Cloud account with Maps API enabled

### 1. Clone and Setup

```bash
git clone https://github.com/fadhlillah2/google-maps-llm-integration.git
cd google-maps-llm-integration

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Google Maps API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable these APIs:
   - Places API
   - Directions API
   - Geocoding API
4. Create an API key:
   - Go to **Credentials** > **Create Credentials** > **API Key**
5. **Secure your API key**:
   - Click on the API key to edit
   - Under "API restrictions", select "Restrict key"
   - Select only the APIs you enabled above
   - Under "Application restrictions", add IP restrictions for production

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your Google Maps API key:

```env
GOOGLE_MAPS_API_KEY=your_api_key_here
```

### 4. Start the Backend

```bash
uvicorn backend.main:app --reload --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### 5. Setup Ollama

```bash
# Install Ollama (if not already installed)
# See: https://ollama.ai

# Pull a model
ollama pull llama3.2

# Verify it's running
ollama list
```

### 6. Setup Open WebUI

```bash
# Install Open WebUI
pip install open-webui

# Start Open WebUI
open-webui serve
```

Access Open WebUI at http://localhost:8080

### 7. Install Custom Tools

1. Open http://localhost:8080
2. Go to **Workspace** > **Tools**
3. Click **+** to create new tool
4. Copy contents of `openwebui_tools/google_maps_places.py` and paste
5. Configure the `BACKEND_URL` valve to `http://localhost:8000`
6. Save and repeat for `google_maps_directions.py`
7. Enable tools for your model in **Workspace** > **Models**

## Usage Examples

Once configured, try these prompts:

```
"Find Italian restaurants near Times Square"

"What are the best coffee shops in Seattle?"

"How do I get from Central Park to the Empire State Building?"

"Give me walking directions from Grand Central to Times Square"

"What's the distance from LAX to Santa Monica?"
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/places/search` | POST | Search for places |
| `/api/v1/places/nearby` | POST | Find nearby places |
| `/api/v1/places/{place_id}` | GET | Get place details |
| `/api/v1/directions` | POST | Get directions |

### Example Request

```bash
curl -X POST http://localhost:8000/api/v1/places/search \
  -H "Content-Type: application/json" \
  -d '{"query": "pizza near Times Square"}'
```

## Project Structure

```
google-maps-llm-integration/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration management
│   ├── models/              # Pydantic models
│   ├── routes/              # API endpoints
│   ├── services/            # Business logic
│   ├── middleware/          # Rate limiting, logging
│   └── tests/               # Test suite
├── openwebui_tools/
│   ├── google_maps_places.py      # Places search tool
│   ├── google_maps_directions.py  # Directions tool
│   └── README.md                  # Tool installation guide
├── .env.example
├── requirements.txt
└── README.md
```

## Security Best Practices

This project follows Google Maps API security best practices:

1. **API Key Protection**
   - Key stored in `.env` file (never committed)
   - Key only used on backend (never exposed to frontend)

2. **API Restrictions**
   - Enable only required APIs
   - Add IP restrictions in production
   - Use separate keys for different environments

3. **Rate Limiting**
   - Default: 30 requests/minute per user
   - Configurable via environment variables
   - Prevents abuse and unexpected charges

4. **Billing Alerts**
   - Set up budget alerts in Google Cloud Console
   - Configure thresholds at 50%, 75%, 100%

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `GOOGLE_MAPS_API_KEY` | (required) | Your Google Maps API key |
| `RATE_LIMIT_PER_MINUTE` | 30 | Max requests per minute |
| `ALLOWED_ORIGINS` | localhost | CORS allowed origins |
| `PORT` | 8000 | Server port |
| `DEBUG` | false | Enable debug mode |

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend

# Run specific test file
pytest backend/tests/test_places.py -v
```

## Troubleshooting

### "Cannot connect to backend"
- Ensure FastAPI is running on port 8000
- Check firewall settings
- Verify `BACKEND_URL` in tool configuration

### "API key invalid"
- Verify key in `.env` file
- Check that required APIs are enabled in Google Cloud
- Ensure no extra whitespace in the key

### "Rate limit exceeded"
- Wait 1 minute before retrying
- Increase `RATE_LIMIT_PER_MINUTE` if needed

### "No results found"
- Try a more specific query
- Include location context (e.g., "near New York")
- Check backend logs for API errors

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `pytest`
5. Submit a pull request

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Open WebUI](https://github.com/open-webui/open-webui) - Self-hosted AI platform
- [Ollama](https://ollama.ai) - Local LLM runner
- [Google Maps Platform](https://developers.google.com/maps) - Location services
