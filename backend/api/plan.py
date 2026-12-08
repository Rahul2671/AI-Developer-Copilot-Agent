from fastapi import APIRouter
from pydantic import BaseModel
from agents.planner_agent import analyze_change
from services.project_validation import validate_project_id

router = APIRouter()


class PlanRequest(BaseModel):
    project_id: str
    change_request: str


@router.post("/")
def plan(request: PlanRequest):
    validate_project_id(request.project_id)
    return analyze_change(request.project_id, request.change_request)