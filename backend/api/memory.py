from fastapi import APIRouter
from rag.memory import get_history, clear_history
from services.project_validation import validate_project_id

router = APIRouter()


@router.get("/{project_id}")
def history(project_id: str):
    validate_project_id(project_id)
    return {"history": get_history(project_id)}


@router.delete("/{project_id}")
def clear(project_id: str):
    validate_project_id(project_id)
    clear_history(project_id)
    return {"status": "cleared"}