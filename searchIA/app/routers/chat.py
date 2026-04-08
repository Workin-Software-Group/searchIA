from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas.chat import ChatInput, ChatResponse, MessageHistory
from app.services.chat_service import chat, get_history
from app.database.session import get_db
from typing import List

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/", response_model=ChatResponse)
def send_message(body: ChatInput, db: Session = Depends(get_db)):
    response = chat(body.message, body.session_id, db)
    return ChatResponse(response=response, session_id=body.session_id)

@router.get("/history/{session_id}", response_model=List[MessageHistory])
def history(session_id: str, db: Session = Depends(get_db)):
    return get_history(session_id, db)