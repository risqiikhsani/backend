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

- `GET /` — Returns a greeting message
- `GET /health` — Health check endpoint
