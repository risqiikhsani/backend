import pytest
from unittest.mock import patch, MagicMock


class FakeModel:
    def __init__(self, id, name):
        self.id = id
        self.name = name


def test_list_models_requires_auth(client):
    response = client.get("/v1/models")
    assert response.status_code == 401


@patch("app.services.openai_service.get_client")
@patch("app.services.google_service.get_client")
def test_list_models_returns_combined_list(mock_google, mock_openai, client, auth_headers):
    mock_openai.return_value = MagicMock(
        models=MagicMock(
            list=MagicMock(
                return_value=[
                    FakeModel(id="gpt-4o"),
                    FakeModel(id="gpt-4o-mini"),
                ]
            )
        )
    )

    mock_google.return_value = MagicMock(
        models=MagicMock(
            list=MagicMock(
                return_value=[
                    FakeModel(name="models/gemini-2.5-flash-lite"),
                    FakeModel(name="models/gemini-1.5-flash"),
                ]
            )
        )
    )

    with patch("app.auth.api_key.get_settings") as mock_settings:
        mock_settings.return_value.secret = "test-secret-key"

        response = client.get("/v1/models", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["object"] == "list"
    assert len(data["data"]) == 4

    ids = [m["id"] for m in data["data"]]
    assert "openai/gpt-4o" in ids
    assert "openai/gpt-4o-mini" in ids
    assert "google/gemini-2.5-flash-lite" in ids
    assert "google/gemini-1.5-flash" in ids


@patch("app.services.openai_service.get_client")
@patch("app.services.google_service.get_client")
def test_list_models_handles_empty_clients(mock_google, mock_openai, client, auth_headers):
    mock_openai.return_value = None
    mock_google.return_value = None

    with patch("app.auth.api_key.get_settings") as mock_settings:
        mock_settings.return_value.secret = "test-secret-key"

        response = client.get("/v1/models", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["data"] == []
