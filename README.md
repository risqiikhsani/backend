# Backend

Simple FastAPI backend deployable to Render.

## Deploy to Render

1. Push this repo to GitHub.
2. Go to [render.com](https://render.com) and connect your GitHub account.
3. Create a new **Blueprint** and point it to `render.yaml`.
4. Render will automatically detect the Python service and deploy.

## Local Development

```bash
pip install -e .
uvicorn main:app --reload
```

## Endpoints

- `GET /` — Returns a greeting message (auth required)
- `GET /health` — Health check endpoint (no auth)
- `POST /v1/chat/completions` — AI gateway for OpenAI and Google models (auth required)

## Environment Variables

| Variable | Description |
|---|---|
| `SECRET` | API key for gateway authentication (your X-API-Key) |
| `OPENAI_API_KEY` | OpenAI API key |
| `GOOGLE_API_KEY` | Google AI API key |

## Using the AI Gateway

Send requests to `/v1/chat/completions` with `X-API-Key` header:

```bash
curl -X POST https://your-service.onrender.com/v1/chat/completions \
  -H "X-API-Key: your_secret_here" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "openai/gpt-4o",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

Model prefixes:
- `openai/gpt-4o` — routes to OpenAI
- `google/gemini-2.0-flash` — routes to Google Gemini
