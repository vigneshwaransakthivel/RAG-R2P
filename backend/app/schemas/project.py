from pydantic import BaseModel
from datetime import datetime

class ProjectCreate(BaseModel):
    title: str
    domain: str = ""
    problem_statement: str = ""
    objective: str = ""
    keywords: str = ""

class ProjectUpdate(ProjectCreate):
    pass

class ProjectOut(ProjectCreate):
    id: int
    created_at: datetime
    paper_count: int = 0

    class Config:
        from_attributes = True
