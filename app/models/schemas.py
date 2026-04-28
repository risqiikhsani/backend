from pydantic import BaseModel


class Message(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: list[Message]
    temperature: float | None = 0.7
    max_tokens: int | None = 1024
    stream: bool | None = False


class ModelObject(BaseModel):
    id: str
    provider: str
    object: str = "model"


class ModelListResponse(BaseModel):
    object: str = "list"
    data: list[ModelObject]
