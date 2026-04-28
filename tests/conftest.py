import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.config import Settings


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def api_key(client):
    with patch("app.config.get_settings") as mock_settings:
        mock_settings.return_value = Settings(
            secret="test-secret-key",
            openai_api_key="test-openai-key",
            google_api_key="test-google-key",
        )
        yield "test-secret-key"


@pytest.fixture
def auth_headers(api_key):
    return {"X-API-Key": "test-secret-key"}
