# Google Maps LLM Integration

A FastAPI backend and two Open WebUI tools that let a local LLM search for places and get directions through Google Maps. The model calls a tool, the tool calls the backend, and the backend calls Google Maps and returns a Markdown summary with links.

## How it works

```
Open WebUI + Ollama  ->  FastAPI backend  ->  Google Maps API
```

1. The user asks a location question in Open WebUI.
2. The model picks a function from one of the tools in `openwebui_tools/`.
3. The tool sends an HTTP request to the backend.
4. The backend calls Google Maps and returns structured JSON plus an `llm_summary` field.
5. The tool passes `llm_summary` to the model. `get_distance` is the exception: it builds a short answer from the first route.

Design notes:

- The API key is read only by the backend. The Open WebUI tools know just the backend URL.
- Summaries are kept short for the model: the first 5 places, or the first 10 steps of a route plus up to 2 alternatives. The JSON response keeps all returned places, routes, and first-leg steps.
- HTML tags are stripped from Google's step instructions.
- When Google returns an error or no route, the backend responds with HTTP 200, `success: false`, and a message the model can relay. Requests that fail schema validation return 422. Malformed coordinates do not: nearby search returns `success: false`, and text search ignores the location.
- Responses carry an `X-Request-ID` header that matches the request's log lines, except for unhandled 500 errors.

## Setup

You need Python 3, a Google Cloud project, and Open WebUI (0.4.0 or later) with an [Ollama](https://ollama.ai) model that supports function calling.

### Backend

```bash
git clone https://github.com/fadhlillah2/google-maps-llm-integration.git
cd google-maps-llm-integration

python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
```

In [Google Cloud Console](https://console.cloud.google.com/), enable the Places API and the Directions API and create an API key. Restrict the key to those two APIs, and add an IP restriction if you deploy the backend. Then set it in `.env`:

```env
GOOGLE_MAPS_API_KEY=your_api_key_here
```

Start the server from the repository root:

```bash
uvicorn backend.main:app --reload --port 8000
```

Interactive API docs are at http://localhost:8000/docs.

### Open WebUI tools

1. In Open WebUI (http://localhost:8080 by default), go to Workspace > Tools.
2. Create a new tool and paste the contents of `openwebui_tools/google_maps_places.py`.
3. Set the `BACKEND_URL` valve if the backend is not at `http://localhost:8000`.
4. Repeat for `openwebui_tools/google_maps_directions.py`.
5. Enable both tools for your model in Workspace > Models.

The functions in each tool are listed in [openwebui_tools/README.md](openwebui_tools/README.md).

Example prompts:

- "Find Italian restaurants near Times Square"
- "Give me walking directions from Grand Central to Times Square"
- "What's the distance from LAX to Santa Monica?"

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/places/search` | POST | Search places by text |
| `/api/v1/places/nearby` | POST | Find places around a `lat,lng` point |
| `/api/v1/places/{place_id}` | GET | Get place details |
| `/api/v1/directions` | POST | Get driving, walking, bicycling, or transit directions |
| `/health` | GET | Service status and version |
| `/ready` | GET | Check that an API key is configured |
| `/ping` | GET | Liveness check |

```bash
curl -X POST http://localhost:8000/api/v1/places/search \
  -H "Content-Type: application/json" \
  -d '{"query": "pizza near Times Square"}'
```

## Configuration

Settings come from environment variables or `.env`.

| Variable | Default | Description |
|----------|---------|-------------|
| `GOOGLE_MAPS_API_KEY` | (required) | Google Maps API key |
| `ALLOWED_ORIGINS` | `http://localhost:3000,http://localhost:8080` | Comma-separated CORS origins |
| `RATE_LIMIT_PER_MINUTE` | 30 | Default request limit; its effect depends on the FastAPI version (see Known limitations) |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | 8000 | Server port |
| `DEBUG` | false | Enable auto-reload |
| `LOG_LEVEL` | INFO | Uvicorn log level |

`HOST`, `PORT`, `DEBUG`, and `LOG_LEVEL` take effect when the server is started with `python -m backend.main`. With the `uvicorn` command above, use its own flags.

## Tests

```bash
pytest
```

The tests replace the Google Maps client with a mock, so they need no API key or network access.

## Known limitations

- The places and directions routes have a fixed limit of 30 requests per minute, set in `backend/routes/`. It is counted per client IP and URL path, so each endpoint, and each place ID, has its own count. All users of one Open WebUI server share these counts.
- `RATE_LIMIT_PER_MINUTE` cannot raise that limit. It sets a separate default limiter that covered the API and health routes when tested with FastAPI 0.115.0, but not with 0.168.5, because the middleware no longer finds routes added through `include_router`.
- `RATE_LIMIT_PER_HOUR` is defined in the settings but not enforced.
- The backend has no authentication, so keep it on a trusted network.
- Nearby search accepts coordinates only. No endpoint converts an address to coordinates.
- The `embed_url` values contain the placeholder `API_KEY`, which must be replaced before use.
- `/ready` checks only that the key is set, not that Google accepts it. A malformed key, such as the placeholder in `.env.example`, makes the places and directions endpoints return 500.
- Directions with `waypoints` return only the first leg of the route, so the distance, duration, and steps stop at the first waypoint.
- The per-user settings `max_results`, `show_detailed_results`, and `show_alternative_routes` appear in Open WebUI but are not used by the tools.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Open WebUI](https://github.com/open-webui/open-webui) - Self-hosted AI platform
- [Ollama](https://ollama.ai) - Local LLM runner
- [Google Maps Platform](https://developers.google.com/maps) - Location services
