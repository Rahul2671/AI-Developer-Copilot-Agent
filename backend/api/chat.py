from fastapi import APIRouter
from pydantic import BaseModel
from services.ai_service import chat_with_agent
from services.project_validation import validate_project_id

router = APIRouter()


class ChatRequest(BaseModel):
    project_id: str
    message: str


@router.post("/")
def chat(request: ChatRequest):
    validate_project_id(request.project_id)
    response = chat_with_agent(request.project_id, request.message)
    return response