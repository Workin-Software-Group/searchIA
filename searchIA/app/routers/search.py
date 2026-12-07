from fastapi import APIRouter

from app.schemas.chat import ChatInput, ProviderSearchResponse
from app.services.chat_service import search_providers


router = APIRouter(prefix="/search", tags=["search"])


@router.post("/providers", response_model=ProviderSearchResponse)
def providers(body: ChatInput):
    return search_providers(
        body.message,
        body.session_id,
        estado=body.estado,
        cidade=body.cidade,
    )
