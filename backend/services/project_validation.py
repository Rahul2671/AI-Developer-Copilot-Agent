import re
from fastapi import HTTPException
from services.project_store import get_project


def validate_project_id(project_id: str):
    if not isinstance(project_id, str) or not re.fullmatch(r"[0-9a-f]{8}", project_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid project ID."
        )

    if not get_project(project_id):
        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    return project_id