from pathlib import Path
import shutil

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.project import Project
from app.models.paper import Paper, ExtractedPage, PaperAnalysis
from app.schemas.paper import PaperOut, AnalysisOut, ComparisonRow
from app.services.pdf_service import PDFService

router = APIRouter(prefix="/api/projects/{project_id}", tags=["papers"])


def require_project(db: Session, project_id: int) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return project


@router.post("/papers/upload", response_model=list[PaperOut])
def upload_papers(
    project_id: int,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    require_project(db, project_id)

    base = Path(settings.storage_path) / "uploads" / f"project_{project_id}"
    base.mkdir(parents=True, exist_ok=True)

    saved = []

    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"{file.filename} is not a PDF")

        safe_name = file.filename.replace("/", "_").replace("\\", "_")
        target = base / safe_name

        with target.open("wb") as out:
            shutil.copyfileobj(file.file, out)

        paper = Paper(
            project_id=project_id,
            filename=safe_name,
            file_path=str(target),
            status="uploaded",
        )

        db.add(paper)
        db.commit()
        db.refresh(paper)

        PDFService.process_paper(db, paper)
        saved.append(paper)

    return saved


@router.get("/papers", response_model=list[PaperOut])
def list_papers(project_id: int, db: Session = Depends(get_db)):
    require_project(db, project_id)

    return (
        db.query(Paper)
        .filter(Paper.project_id == project_id)
        .order_by(Paper.uploaded_at.desc())
        .all()
    )


@router.post("/papers/{paper_id}/process", response_model=PaperOut)
def process_paper(project_id: int, paper_id: int, db: Session = Depends(get_db)):
    require_project(db, project_id)

    paper = (
        db.query(Paper)
        .filter(Paper.id == paper_id, Paper.project_id == project_id)
        .first()
    )

    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    db.query(PaperAnalysis).filter(PaperAnalysis.paper_id == paper_id).delete()
    db.query(ExtractedPage).filter(ExtractedPage.paper_id == paper_id).delete()
    db.commit()

    return PDFService.process_paper(db, paper)


@router.delete("/papers/{paper_id}")
def delete_paper(project_id: int, paper_id: int, db: Session = Depends(get_db)):
    require_project(db, project_id)

    paper = (
        db.query(Paper)
        .filter(Paper.id == paper_id, Paper.project_id == project_id)
        .first()
    )

    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    file_path = Path(paper.file_path)

    db.query(PaperAnalysis).filter(PaperAnalysis.paper_id == paper_id).delete()
    db.query(ExtractedPage).filter(ExtractedPage.paper_id == paper_id).delete()

    db.delete(paper)
    db.commit()

    if file_path.exists():
        file_path.unlink()

    return {"message": "Paper deleted successfully"}


@router.get("/analysis", response_model=list[AnalysisOut])
def get_analysis(project_id: int, db: Session = Depends(get_db)):
    require_project(db, project_id)

    rows = (
        db.query(Paper, PaperAnalysis)
        .join(PaperAnalysis, PaperAnalysis.paper_id == Paper.id)
        .filter(Paper.project_id == project_id)
        .order_by(PaperAnalysis.relevance_score.desc())
        .all()
    )

    return [
        AnalysisOut(
            paper_id=paper.id,
            filename=paper.filename,
            title=analysis.title or "",
            abstract=analysis.abstract or "",
            methodology=analysis.methodology or "",
            dataset=analysis.dataset or "",
            result=analysis.result or "",
            limitation=analysis.limitation or "",
            future_scope=analysis.future_scope or "",
            gap_matrix=analysis.gap_matrix or "",
            improvement=analysis.improvement or "",
            relevance_score=analysis.relevance_score or 0.0,
            relevance_reason=analysis.relevance_reason or "",
            novelty_score=analysis.novelty_score or 0.0,
            novelty_reason=analysis.novelty_reason or "",
        )
        for paper, analysis in rows
    ]


@router.get("/comparison", response_model=list[ComparisonRow])
def get_comparison(project_id: int, db: Session = Depends(get_db)):
    require_project(db, project_id)

    rows = (
        db.query(Paper, PaperAnalysis)
        .join(PaperAnalysis, PaperAnalysis.paper_id == Paper.id)
        .filter(Paper.project_id == project_id)
        .order_by(PaperAnalysis.relevance_score.desc())
        .all()
    )

    return [
        ComparisonRow(
            paper_id=paper.id,
            paper_name=paper.filename,
            relevance_score=analysis.relevance_score or 0.0,
            gap_matrix=analysis.gap_matrix or "",
            improvement=analysis.improvement or "",
        )
        for paper, analysis in rows
    ]