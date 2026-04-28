# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Run the server
uvicorn app.main:app --reload

# Install dependencies
pip install -e .

# Run all tests (integration tests excluded by default)
pytest

# Run a single test file
pytest tests/test_chat.py

# Run a single test
pytest tests/test_chat.py::test_chat_openai_success -v

# Run integration tests (requires live API keys)
pytest tests/integration/ -v
```

## Architecture

This is a FastAPI-based AI Gateway that routes OpenAI and Google Gemini models behind a single API key.

### Routing convention

Model identifiers use a `provider/` prefix:
- `openai/<model>` — routes to OpenAI (`app/services/openai_service.py`)
- `google/<model>` or `gemini/<model>` — routes to Google Gemini (`app/services/google_service.py`)

Unknown prefixes return HTTP 400.

### Key files

| File | Purpose |
|---|---|
| `app/main.py` | FastAPI app and router registration |
| `app/config.py` | Environment-driven settings (`.env` loaded via `pydantic_settings`) |
| `app/auth/api_key.py` | `X-API-Key` header verification |
| `app/routers/chat.py` | `POST /v1/chat/completions` — dispatches by model prefix |
| `app/routers/models.py` | `GET /v1/models` — aggregates from both providers |
| `app/services/openai_service.py` | OpenAI client singleton, streaming + non-streaming |
| `app/services/google_service.py` | Google GenAI client singleton, streaming + non-streaming |

### Configuration (environment variables)

| Variable | Used by |
|---|---|
| `SECRET` | Auth (`app/auth/api_key.py`) |
| `OPENAI_API_KEY` | `openai_service` |
| `GOOGLE_API_KEY` | `google_service` |

### Testing approach

Tests mock the API clients (`openai_service.get_client`, `google_service.get_client`) and settings via `patch`. Auth is handled by the `auth_headers` fixture in `tests/conftest.py`, which patches `app.auth.api_key.get_settings` to return a known test secret.