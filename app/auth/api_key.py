from fastapi import Header, HTTPException, Depends
from fastapi.security import APIKeyHeader

from app.config import get_settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(x_api_key: str = Header(None)) -> str:
    settings = get_settings()
    if not x_api_key or x_api_key != settings.secret:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return x_api_key
