"""
Integration test configuration.

Loads .env and provides fixtures for hitting real APIs via the app router.
Tests are deliberately NOT included in the normal pytest run — run them with:
    pytest tests/integration/ -v
"""

import os
import pytest
from pathlib import Path

# Load .env so API keys are in os.environ before any app module is imported
from dotenv import load_dotenv
load_dotenv(Path(__file__).parents[2] / ".env")


# ---------------------------------------------------------------------------
# Skip helpers
# ---------------------------------------------------------------------------

def _env(key: str) -> str | None:
    return os.environ.get(key)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def api_secret() -> str:
    secret = _env("SECRET")
    if not secret:
        pytest.skip("SECRET env var not set")
    return secret


@pytest.fixture(scope="session")
def auth_headers(api_secret: str) -> dict:
    return {"X-API-Key": api_secret}


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.environ.get("TEST_BASE_URL", "")


@pytest.fixture(scope="session")
def openai_model() -> str:
    return os.environ.get("TEST_OPENAI_MODEL", "gpt-4o-mini")


@pytest.fixture(scope="session")
def google_model() -> str:
    return os.environ.get("TEST_GOOGLE_MODEL", "gemini-2.5-flash-lite")


@pytest.fixture(scope="session")
def live_client(base_url: str, api_secret: str):
    """
    HTTP client pointing at either:
      - a live running server (when TEST_BASE_URL is set), or
      - the FastAPI app in-process via TestClient (default).

    In both cases the app calls the real OpenAI / Google APIs.
    """
    if base_url:
        import httpx
        client = httpx.Client(base_url=base_url, headers={"X-API-Key": api_secret}, timeout=60)
        yield client
        client.close()
        return

    # In-process via TestClient — resets cached clients so real env keys are used
    from app.config import get_settings
    from app.services import openai_service, google_service

    openai_service._client = None
    google_service._client = None
    get_settings.cache_clear()

    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app, raise_server_exceptions=True)
    client.headers["X-API-Key"] = api_secret
    yield client
