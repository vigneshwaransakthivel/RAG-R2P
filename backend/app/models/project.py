from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    domain = Column(String(255), default="")
    problem_statement = Column(Text, default="")
    objective = Column(Text, default="")
    keywords = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    papers = relationship("Paper", back_populates="project", cascade="all, delete-orphan")
