from fastapi import APIRouter
from services.project_store import get_project
from services.project_validation import validate_project_id

router = APIRouter()


@router.get("/{project_id}")
def get_project_info(project_id: str):
    validate_project_id(project_id)
    return get_project(project_id)