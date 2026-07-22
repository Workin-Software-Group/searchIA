from fastapi import APIRouter
from app.schemas.chat import (
    ChatInput,
    ChatResponse,
    MessageHistory,
    RequestDraftInput,
    RequestDraftResponse,
)
from app.services.chat_service import chat, generate_request_draft, get_history
from typing import List

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/", response_model=ChatResponse)
def send_message(body: ChatInput):
    response = chat(body.message, body.session_id)
    return ChatResponse(response=response, session_id=body.session_id)


@router.post("/request-drafts", response_model=RequestDraftResponse)
def request_draft(body: RequestDraftInput):
    return generate_request_draft(body.message, body.categories)


@router.get("/history/{session_id}", response_model=List[MessageHistory])
def history(session_id: str):
    return get_history(session_id)
