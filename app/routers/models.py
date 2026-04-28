from fastapi import APIRouter, Depends

from app.auth.api_key import verify_api_key
from app.models.schemas import ModelListResponse, ModelObject
from app.services import openai_service, google_service

router = APIRouter()


@router.get("/v1/models", response_model=ModelListResponse)
async def list_models(_api_key: str = Depends(verify_api_key)) -> ModelListResponse:
    openai_models = openai_service.list_models()
    google_models = google_service.list_models()

    return ModelListResponse(
        data=[
            ModelObject(**m)
            for m in openai_models + google_models
        ]
    )
