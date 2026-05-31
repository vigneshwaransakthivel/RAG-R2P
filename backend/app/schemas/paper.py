from pydantic import BaseModel
from datetime import datetime

class PaperOut(BaseModel):
    id: int
    project_id: int
    filename: str
    status: str
    page_count: int
    uploaded_at: datetime

    class Config:
        from_attributes = True

class AnalysisOut(BaseModel):
    paper_id: int
    filename: str
    title: str = ""
    abstract: str = ""
    methodology: str = ""
    dataset: str = ""
    result: str = ""
    limitation: str = ""
    future_scope: str = ""
    relevance_score: float = 0.0
    relevance_reason: str = ""
    gap_matrix: str = ""
    improvement: str = ""
    novelty_score: float = 0.0
    novelty_reason: str = ""

class ComparisonRow(BaseModel):
    paper_id: int
    paper_name: str
    relevance_score: float
    gap_matrix: str = ""
    improvement: str = ""
