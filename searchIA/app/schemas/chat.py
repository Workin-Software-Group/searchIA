# Define o formato dos dados que entram e saem da API.
from pydantic import BaseModel
from datetime import datetime
from typing import Any

class ChatInput(BaseModel):
    message: str
    session_id: str = "default"

class ChatResponse(BaseModel):
    response: str
    session_id: str


class ProviderSearchResponse(BaseModel):
    response: str
    session_id: str
    providers: list[dict[str, Any]] = []

class MessageHistory(BaseModel):
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True
