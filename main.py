from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import StreamingResponse
from fastapi.security import APIKeyHeader
from dotenv import load_dotenv
from pydantic import BaseModel
from google import genai
from openai import OpenAI
import os

load_dotenv()

app = FastAPI()

API_KEY = os.getenv("SECRET")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
google_client = genai.Client(api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(x_api_key: str = Header(None)):
    if x_api_key is None or x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


class Message(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: list[Message]
    temperature: float | None = 0.7
    max_tokens: int | None = 1024
    stream: bool | None = False


@app.get("/v1/models", dependencies=[Depends(verify_api_key)])
async def list_models():
    models = []

    if openai_client:
        try:
            openai_models = openai_client.models.list()
            for m in openai_models:
                models.append({
                    "id": f"openai/{m.id}",
                    "provider": "openai",
                    "object": "model",
                })
        except Exception:
            pass

    if google_client:
        try:
            google_models = google_client.models.list()
            for m in google_models:
                models.append({
                    "id": f"google/{m.name.removeprefix('models/')}",
                    "provider": "google",
                    "object": "model",
                })
        except Exception:
            pass

    return {
        "object": "list",
        "data": models,
    }


@app.post("/v1/chat/completions", dependencies=[Depends(verify_api_key)])
async def chat_completions(payload: ChatCompletionRequest):
    model = payload.model.lower()

    if model.startswith("openai/"):
        return await openai_chat(model.removeprefix("openai/"), payload)
    elif model.startswith("google/") or model.startswith("gemini/"):
        return await google_chat(model.removeprefix("google/").removeprefix("gemini/"), payload)
    else:
        raise HTTPException(
            status_code=400,
            detail="Model must be prefixed with 'openai/' or 'google/' (e.g., openai/gpt-4o, google/gemini-2.5-flash-lite)",
        )


async def openai_chat(model: str, payload: ChatCompletionRequest):
    if not openai_client:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY not configured")

    messages = [{"role": m.role, "content": m.content} for m in payload.messages]

    if payload.stream:
        return StreamingResponse(
            openai_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=payload.temperature,
                max_tokens=payload.max_tokens,
                stream=True,
            ),
            media_type="text/event-stream",
        )

    response = openai_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=payload.temperature,
        max_tokens=payload.max_tokens,
    )

    return response


async def google_chat(model: str, payload: ChatCompletionRequest):
    if not google_client:
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY not configured")

    system_instruction = ""
    conversation = []
    for m in payload.messages:
        if m.role == "system":
            system_instruction = m.content
        else:
            conversation.append(m.content)

    prompt = "\n".join(conversation)
    model_name = f"models/{model}"

    if payload.stream:
        return StreamingResponse(
            google_client.models.generate_content_stream(
                model=model_name,
                contents=prompt,
                config={
                    "system_instruction": system_instruction,
                    "generation_config": {
                        "temperature": payload.temperature,
                        "max_output_tokens": payload.max_tokens,
                    },
                },
            ),
            media_type="text/event-stream",
        )

    response = google_client.models.generate_content(
        model=model_name,
        contents=prompt,
        config={
            "system_instruction": system_instruction,
            "generation_config": {
                "temperature": payload.temperature,
                "max_output_tokens": payload.max_tokens,
            },
        },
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


# --- Existing endpoints ---

@app.get("/", dependencies=[Depends(verify_api_key)])
def root():
    return {"message": "Hello from FastAPI on Render!"}


@app.get("/health")
def health():
    return {"status": "healthy"}
