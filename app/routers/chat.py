from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.auth.api_key import verify_api_key
from app.models.schemas import ChatCompletionRequest
from app.services import openai_service, google_service

router = APIRouter()


@router.post("/v1/chat/completions")
async def chat_completions(
    payload: ChatCompletionRequest,
    _api_key: str = Depends(verify_api_key),
):
    model = payload.model.lower()

    if model.startswith("openai/"):
        return await openai_service.chat(model.removeprefix("openai/"), payload)
    elif model.startswith("google/") or model.startswith("gemini/"):
        return await google_service.chat(model.removeprefix("google/").removeprefix("gemini/"), payload)
    else:
        raise HTTPException(
            status_code=400,
            detail="Model must be prefixed with 'openai/' or 'google/' (e.g., openai/gpt-4o, google/gemini-2.5-flash-lite)",
        )
