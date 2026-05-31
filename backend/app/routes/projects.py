from pathlib import Path
import shutil

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.config import settings
from app.models.project import Project
from app.models.paper import Paper
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db)):
    rows = (
        db.query(Project, func.count(Paper.id).label("paper_count"))
        .outerjoin(Paper, Paper.project_id == Project.id)
        .group_by(Project.id)
        .order_by(Project.created_at.desc())
        .all()
    )

    result = []

    for project, count in rows:
        item = ProjectOut.model_validate(project)
        item.paper_count = count
        result.append(item)

    return result


@router.post("", response_model=ProjectOut)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    project = Project(**payload.model_dump())

    db.add(project)
    db.commit()
    db.refresh(project)

    item = ProjectOut.model_validate(project)
    item.paper_count = 0

    return item


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    item = ProjectOut.model_validate(project)
    item.paper_count = db.query(Paper).filter(Paper.project_id == project_id).count()

    return item


@router.put("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    for key, value in payload.model_dump().items():
        setattr(project, key, value)

    db.commit()
    db.refresh(project)

    item = ProjectOut.model_validate(project)
    item.paper_count = db.query(Paper).filter(Paper.project_id == project_id).count()

    return item


@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    project_upload_folder = Path(settings.storage_path) / "uploads" / f"project_{project_id}"

    if project_upload_folder.exists():
        shutil.rmtree(project_upload_folder, ignore_errors=True)

    db.delete(project)
    db.commit()

    return {"message": "Project deleted successfully"}