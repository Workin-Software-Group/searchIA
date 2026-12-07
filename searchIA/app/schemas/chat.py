# Define o formato dos dados que entram e saem da API.
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Any

class ChatInput(BaseModel):
    message: str
    session_id: str = "default"
    estado: str | None = None
    cidade: str | None = None


class RequestDraftInput(BaseModel):
    message: str
    categories: list[str] = Field(default_factory=list)


class ChatResponse(BaseModel):
    response: str
    session_id: str


class RequestDraftResponse(BaseModel):
    title: str
    description: str
    urgency: str
    category_hint: str | None = None


class ProviderSearchResponse(BaseModel):
    response: str
    session_id: str
    providers: list[dict[str, Any]] = Field(default_factory=list)

class MessageHistory(BaseModel):
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True
