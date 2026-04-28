# Backend

AI Gateway REST API — routes OpenAI and Google Gemini models behind a single API key.

## Deploy to Render

1. Push this repo to GitHub.
2. Go to [render.com](https://render.com) and connect your GitHub account.
3. Create a new **Blueprint** and point it to `render.yaml`.
4. Add environment variables in Render dashboard: `SECRET`, `OPENAI_API_KEY`, `GOOGLE_API_KEY`.
5. Render auto-deploys on every push to `main`.

## Local Development

```bash
pip install -e .
uvicorn app.main:app --reload
```

## Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | No | Health check |
| GET | `/v1/models` | Yes | List available models |
| POST | `/v1/chat/completions` | Yes | Chat completions |

## Authentication

All auth-required endpoints need the header:
```
X-API-Key: your_secret_here
```

## Environment Variables

| Variable | Description |
|---|---|
| `SECRET` | API key for gateway authentication |
| `OPENAI_API_KEY` | OpenAI API key |
| `GOOGLE_API_KEY` | Google AI API key |

## Examples

**List models:**
```bash
curl https://your-service.onrender.com/v1/models \
  -H "X-API-Key: your_secret_here"
```

**Chat with OpenAI:**
```bash
curl -X POST https://your-service.onrender.com/v1/chat/completions \
  -H "X-API-Key: your_secret_here" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "openai/gpt-4o",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

**Chat with Gemini:**
```bash
curl -X POST https://your-service.onrender.com/v1/chat/completions \
  -H "X-API-Key: your_secret_here" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "google/gemini-2.5-flash-lite",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

**With system prompt:**
```bash
curl -X POST https://your-service.onrender.com/v1/chat/completions \
  -H "X-API-Key: your_secret_here" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "openai/gpt-4o",
    "messages": [
      {"role": "system", "content": "You are a pirate."},
      {"role": "user", "content": "Hello!"}
    ]
  }'
```
