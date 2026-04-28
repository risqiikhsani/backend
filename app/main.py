from fastapi import FastAPI

from app.routers import chat, health, models

app = FastAPI(title="AI Gateway", version="1.0.0")

app.include_router(health.router)
app.include_router(models.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {"message": "Hello from FastAPI on Render!"}
