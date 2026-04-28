from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.security import APIKeyHeader
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

API_KEY = os.getenv("SECRET")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(x_api_key: str = Header(None)):
    if x_api_key is None or x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


@app.get("/", dependencies=[Depends(verify_api_key)])
def root():
    return {"message": "Hello from FastAPI on Render!"}


@app.get("/health")
def health():
    return {"status": "healthy"}
