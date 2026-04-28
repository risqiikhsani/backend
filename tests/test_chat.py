import pytest
from unittest.mock import patch, MagicMock


class FakeChoice:
    def __init__(self, content):
        self.message = MagicMock(content=content)
        self.finish_reason = "stop"
        self.index = 0


class FakeChatCompletion:
    def __init__(self, content, model="gpt-4o"):
        self.id = "chatcmpl-test"
        self.model = model
        self.choices = [FakeChoice(content)]
        self.usage = MagicMock(prompt_tokens=10, completion_tokens=5, total_tokens=15)


class FakeCandidate:
    def __init__(self, text):
        self.content = MagicMock(parts=[MagicMock(text=text)])


class FakeGenerateContentResponse:
    def __init__(self, text):
        self.text = text
        self.candidates = [FakeCandidate(text)]


class FakeStreamChunk:
    def __init__(self, text):
        self.text = text


def test_chat_requires_auth(client):
    response = client.post(
        "/v1/chat/completions",
        json={"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": "hi"}]},
    )
    assert response.status_code == 401


def test_chat_rejects_unknown_model_prefix(client, auth_headers):
    with patch("app.auth.api_key.get_settings") as mock_settings:
        mock_settings.return_value.secret = "test-secret-key"

        response = client.post(
            "/v1/chat/completions",
            headers=auth_headers,
            json={"model": "anthropic/claude-3", "messages": [{"role": "user", "content": "hi"}]},
        )

    assert response.status_code == 400
    assert "openai/" in response.json()["detail"] or "google/" in response.json()["detail"]


@patch("app.services.openai_service.get_client")
def test_chat_openai_success(mock_get_client, client, auth_headers):
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = FakeChatCompletion("Hello from GPT!")
    mock_get_client.return_value = mock_client

    with patch("app.auth.api_key.get_settings") as mock_settings:
        mock_settings.return_value.secret = "test-secret-key"

        response = client.post(
            "/v1/chat/completions",
            headers=auth_headers,
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [{"role": "user", "content": "say hi"}],
                "temperature": 0.5,
                "max_tokens": 100,
            },
        )

    assert response.status_code == 200
    data = response.json()
    assert "choices" in data
    assert data["choices"][0]["message"]["content"] == "Hello from GPT!"
    mock_client.chat.completions.create.assert_called_once()
    call_kwargs = mock_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["model"] == "gpt-4o-mini"
    assert call_kwargs["temperature"] == 0.5
    assert call_kwargs["max_tokens"] == 100


@patch("app.services.openai_service.get_client")
def test_chat_openai_passes_system_message(mock_get_client, client, auth_headers):
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = FakeChatCompletion("Arrr!")
    mock_get_client.return_value = mock_client

    with patch("app.auth.api_key.get_settings") as mock_settings:
        mock_settings.return_value.secret = "test-secret-key"

        response = client.post(
            "/v1/chat/completions",
            headers=auth_headers,
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "You are a pirate."},
                    {"role": "user", "content": "say hi"},
                ],
            },
        )

    assert response.status_code == 200
    call_kwargs = mock_client.chat.completions.create.call_args.kwargs
    messages = call_kwargs["messages"]
    assert messages[0]["role"] == "system"
    assert messages[0]["content"] == "You are a pirate."


@patch("app.services.google_service.get_client")
def test_chat_google_success(mock_get_client, client, auth_headers):
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = FakeGenerateContentResponse(
        "Hello from Gemini!"
    )
    mock_get_client.return_value = mock_client

    with patch("app.auth.api_key.get_settings") as mock_settings:
        mock_settings.return_value.secret = "test-secret-key"

        response = client.post(
            "/v1/chat/completions",
            headers=auth_headers,
            json={
                "model": "google/gemini-2.5-flash-lite",
                "messages": [{"role": "user", "content": "say hi"}],
                "temperature": 0.7,
                "max_tokens": 256,
            },
        )

    assert response.status_code == 200
    data = response.json()
    assert "choices" in data
    assert data["choices"][0]["message"]["content"] == "Hello from Gemini!"
    assert data["model"] == "google/gemini-2.5-flash-lite"
    mock_client.models.generate_content.assert_called_once()


@patch("app.services.google_service.get_client")
def test_chat_google_gemini_prefix(mock_get_client, client, auth_headers):
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = FakeGenerateContentResponse("hi")
    mock_get_client.return_value = mock_client

    with patch("app.auth.api_key.get_settings") as mock_settings:
        mock_settings.return_value.secret = "test-secret-key"

        response = client.post(
            "/v1/chat/completions",
            headers=auth_headers,
            json={
                "model": "gemini/gemini-2.5-flash-lite",
                "messages": [{"role": "user", "content": "hi"}],
            },
        )

    assert response.status_code == 200
    call_kwargs = mock_client.models.generate_content.call_args.kwargs
    assert call_kwargs["model"] == "models/gemini-2.5-flash-lite"


@patch("app.services.google_service.get_client")
def test_chat_google_passes_system_instruction(mock_get_client, client, auth_headers):
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = FakeGenerateContentResponse("Arrr!")
    mock_get_client.return_value = mock_client

    with patch("app.auth.api_key.get_settings") as mock_settings:
        mock_settings.return_value.secret = "test-secret-key"

        response = client.post(
            "/v1/chat/completions",
            headers=auth_headers,
            json={
                "model": "google/gemini-2.5-flash-lite",
                "messages": [
                    {"role": "system", "content": "You are a pirate."},
                    {"role": "user", "content": "say hi"},
                ],
            },
        )

    assert response.status_code == 200
    call_kwargs = mock_client.models.generate_content.call_args.kwargs
    assert call_kwargs["config"]["system_instruction"] == "You are a pirate."
