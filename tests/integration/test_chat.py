"""
Integration tests for /v1/chat/completions against real APIs.

These tests hit the actual OpenAI and Google APIs via the app's router,
so they are slow and require live credentials. By default they run with
TestClient (in-process) but can be pointed at a live server via TEST_BASE_URL.

Run only when you want to validate the real integration:
    pytest tests/integration/ -v

Or against a running server:
    TEST_BASE_URL=http://localhost:8000 pytest tests/integration/ -v

Environment variables required:
    SECRET          — gateway API key
    OPENAI_API_KEY  — OpenAI key (required for OpenAI tests)
    GOOGLE_API_KEY  — Google key  (required for Google tests)

Optional:
    TEST_OPENAI_MODEL   (default: gpt-4o-mini)
    TEST_GOOGLE_MODEL   (default: gemini-2.5-flash-lite)
"""

import pytest
import os
import json
from contextlib import contextmanager
from starlette.testclient import TestClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def require(key: str) -> str:
    val = os.environ.get(key)
    if not val:
        pytest.skip(f"{key} not set — skipping test")
    return val



# ---------------------------------------------------------------------------
# OpenAI — non-streaming
# ---------------------------------------------------------------------------

def test_openai_basic(live_client, openai_model: str):
    """POST /v1/chat/completions → real response from OpenAI (non-streaming)."""
    require("OPENAI_API_KEY")

    response = live_client.post(
        "/v1/chat/completions",
        json={
            "model": f"openai/{openai_model}",
            "messages": [{"role": "user", "content": "Reply with exactly one word: hello"}],
            "temperature": 0,
            "max_tokens": 10,
        },
    )

    assert response.status_code == 200, f"Unexpected {response.status_code}: {response.text}"
    data = response.json()

    # Validate OpenAI-style response structure
    assert "id" in data
    assert "model" in data
    assert data["model"] == f"openai/{openai_model}"
    assert "choices" in data
    assert len(data["choices"]) == 1
    assert data["choices"][0]["finish_reason"] == "stop"
    assert "content" in data["choices"][0]["message"]
    assert len(data["choices"][0]["message"]["content"]) > 0
    assert "usage" in data


# ---------------------------------------------------------------------------
# Google — non-streaming
# ---------------------------------------------------------------------------

def test_google_basic(live_client, google_model: str):
    """POST /v1/chat/completions → real response from Google Gemini (non-streaming)."""
    require("GOOGLE_API_KEY")

    response = live_client.post(
        "/v1/chat/completions",
        json={
            "model": f"google/{google_model}",
            "messages": [{"role": "user", "content": "Reply with exactly one word: hello"}],
            "temperature": 0,
            "max_tokens": 10,
        },
    )

    assert response.status_code == 200, f"Unexpected {response.status_code}: {response.text}"
    data = response.json()

    # Validate OpenAI-compatible response shape (as returned by google_service.py)
    assert "id" in data
    assert "model" in data
    assert data["model"] == f"google/{google_model}"
    assert "choices" in data
    assert len(data["choices"]) == 1
    assert data["choices"][0]["finish_reason"] == "stop"
    assert "content" in data["choices"][0]["message"]
    assert len(data["choices"][0]["message"]["content"]) > 0



# ---------------------------------------------------------------------------
# Auth & error handling
# ---------------------------------------------------------------------------

def test_rejects_missing_api_key():
    """Endpoints that require auth return 401 without X-API-Key."""
    from fastapi.testclient import TestClient
    from app.main import app
    from app.config import get_settings
    get_settings.cache_clear()
    client = TestClient(app, raise_server_exceptions=True)

    response = client.post(
        "/v1/chat/completions",
        json={"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": "hi"}]},
    )
    assert response.status_code == 401


def test_rejects_invalid_api_key():
    """Invalid X-API-Key returns 401."""
    from fastapi.testclient import TestClient
    from app.main import app
    from app.config import get_settings
    get_settings.cache_clear()
    client = TestClient(app, raise_server_exceptions=True)

    response = client.post(
        "/v1/chat/completions",
        headers={"X-API-Key": "wrong-key"},
        json={"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": "hi"}]},
    )
    assert response.status_code == 401


def test_rejects_unknown_provider(live_client):
    """Model without openai/ or google/ prefix returns 400."""
    response = live_client.post(
        "/v1/chat/completions",
        json={
            "model": "claude-3-opus",
            "messages": [{"role": "user", "content": "hi"}],
        },
    )
    assert response.status_code == 400
    assert "openai/" in response.json()["detail"] or "google/" in response.json()["detail"]
