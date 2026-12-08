from fastapi import APIRouter
from pydantic import BaseModel
from agents.explain_agent import explain_file
from services.project_validation import validate_project_id

router = APIRouter()


class ExplainRequest(BaseModel):
    project_id: str
    file_path: str


@router.post("/")
def explain(request: ExplainRequest):
    validate_project_id(request.project_id)
    result = explain_file(request.project_id, request.file_path)
    return result
