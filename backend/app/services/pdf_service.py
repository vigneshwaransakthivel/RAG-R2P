from pathlib import Path
import fitz
from sqlalchemy.orm import Session

from app.models.paper import Paper, ExtractedPage, PaperAnalysis
from app.models.project import Project
from app.services.analysis_service import analyse_paper_text


class PDFService:
    @staticmethod
    def process_paper(db: Session, paper: Paper):
        paper.status = "extracting"
        db.commit()

        try:
            # Remove old extracted pages and old analysis if reprocessing
            db.query(ExtractedPage).filter(ExtractedPage.paper_id == paper.id).delete()
            db.query(PaperAnalysis).filter(PaperAnalysis.paper_id == paper.id).delete()
            db.commit()

            doc = fitz.open(paper.file_path)
            paper.page_count = doc.page_count

            full_text_parts: list[str] = []

            for index, page in enumerate(doc, start=1):
                text = page.get_text("text") or ""
                full_text_parts.append(text)

                db.add(
                    ExtractedPage(
                        project_id=paper.project_id,
                        paper_id=paper.id,
                        page_number=index,
                        extracted_text=text,
                    )
                )

            doc.close()

            full_text = "\n".join(full_text_parts)

            project = db.query(Project).filter(Project.id == paper.project_id).first()
            if not project:
                raise ValueError("Project not found while processing paper.")

            analysis_data = analyse_paper_text(project, paper.filename, full_text)

            analysis = PaperAnalysis(
                project_id=paper.project_id,
                paper_id=paper.id,

                title=analysis_data.get("title", ""),
                abstract=analysis_data.get("abstract", ""),
                methodology=analysis_data.get("methodology", ""),
                dataset=analysis_data.get("dataset", ""),
                result=analysis_data.get("result", ""),
                limitation=analysis_data.get("limitation", ""),
                future_scope=analysis_data.get("future_scope", ""),

                gap_matrix=analysis_data.get("gap_matrix", ""),
                improvement=analysis_data.get("improvement", ""),

                relevance_score=analysis_data.get("relevance_score", 0.0),
                relevance_reason=analysis_data.get("relevance_reason", ""),

                novelty_score=analysis_data.get("novelty_score", 0.0),
                novelty_reason=analysis_data.get("novelty_reason", ""),
            )

            db.add(analysis)

            paper.status = "analysed"
            db.commit()
            db.refresh(paper)

            return paper

        except Exception as exc:
            paper.status = "failed"
            db.commit()
            raise exc