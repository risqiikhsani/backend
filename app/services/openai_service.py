from fastapi.responses import StreamingResponse
from openai import OpenAI

from app.config import get_settings
from app.models.schemas import ChatCompletionRequest

_client: OpenAI | None = None


def get_client() -> OpenAI | None:
    global _client
    if _client is None:
        settings = get_settings()
        if settings.openai_api_key:
            _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def list_models() -> list[dict]:
    client = get_client()
    if not client:
        return []

    try:
        return [
            {
                "id": f"openai/{m.id}",
                "provider": "openai",
                "object": "model",
            }
            for m in client.models.list()
        ]
    except Exception:
        return []


async def chat(model: str, payload: ChatCompletionRequest) -> StreamingResponse | dict:
    client = get_client()
    if not client:
        raise RuntimeError("OPENAI_API_KEY not configured")

    messages = [{"role": m.role, "content": m.content} for m in payload.messages]

    if payload.stream:
        return StreamingResponse(
            client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=payload.temperature,
                max_tokens=payload.max_tokens,
                stream=True,
            ),
            media_type="text/event-stream",
        )

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=payload.temperature,
        max_tokens=payload.max_tokens,
    )

    # Preserve the user-provided model identifier (e.g. "openai/gpt-4o-mini")
    # instead of returning the raw server model ID (e.g. "gpt-4o-mini-2024-07-18")
    response.model = f"openai/{model}"
    return response
