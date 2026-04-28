from fastapi.responses import StreamingResponse
from google import genai

from app.config import get_settings
from app.models.schemas import ChatCompletionRequest

_client: genai.Client | None = None


def get_client() -> genai.Client | None:
    global _client
    if _client is None:
        settings = get_settings()
        if settings.google_api_key:
            _client = genai.Client(api_key=settings.google_api_key)
    return _client


def list_models() -> list[dict]:
    client = get_client()
    if not client:
        return []

    try:
        return [
            {
                "id": f"google/{m.name.removeprefix('models/')}",
                "provider": "google",
                "object": "model",
            }
            for m in client.models.list()
        ]
    except Exception:
        return []


async def chat(model: str, payload: ChatCompletionRequest) -> StreamingResponse | dict:
    client = get_client()
    if not client:
        raise RuntimeError("GOOGLE_API_KEY not configured")

    system_instruction = ""
    conversation = []
    for m in payload.messages:
        if m.role == "system":
            system_instruction = m.content
        else:
            conversation.append(m.content)

    prompt = "\n".join(conversation)
    model_name = f"models/{model}"

    config_dict = {
        "system_instruction": system_instruction,
        "temperature": payload.temperature,
        "max_output_tokens": payload.max_tokens,
    }

    if payload.stream:
        return StreamingResponse(
            client.models.generate_content_stream(
                model=model_name,
                contents=prompt,
                config=config_dict,
            ),
            media_type="text/event-stream",
        )

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=config_dict,
    )

    gemini_text = response.text

    return {
        "id": "gateway-" + model,
        "model": f"google/{model}",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": gemini_text},
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        },
    }
