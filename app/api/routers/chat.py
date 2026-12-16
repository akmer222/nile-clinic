from fastapi import APIRouter, Depends

from app.api.deps import get_clinic_service
from app.api.schemas import ChatRequest, ChatResponse
from app.services.clinic import ClinicService

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, service: ClinicService = Depends(get_clinic_service)):
    return ChatResponse(answer=service.answer(body.message))