from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    status = Column(String(50), default="uploaded")
    page_count = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="papers")
    pages = relationship("ExtractedPage", back_populates="paper", cascade="all, delete-orphan")
    analysis = relationship("PaperAnalysis", back_populates="paper", uselist=False, cascade="all, delete-orphan")

class ExtractedPage(Base):
    __tablename__ = "extracted_pages"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False, index=True)
    page_number = Column(Integer, nullable=False)
    extracted_text = Column(Text, default="")

    paper = relationship("Paper", back_populates="pages")

class PaperAnalysis(Base):
    __tablename__ = "paper_analyses"


    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False, unique=True, index=True)
    title = Column(Text, default="")
    abstract = Column(Text, default="")
    methodology = Column(Text, default="")
    dataset = Column(Text, default="")
    result = Column(Text, default="")
    limitation = Column(Text, default="")
    future_scope = Column(Text, default="")
    gap_matrix = Column(Text, default="")
    improvement = Column(Text, default="")
    novelty_score = Column(Float, default=0.0)
    novelty_reason = Column(Text, default="")
    relevance_score = Column(Float, default=0.0)
    relevance_reason = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    paper = relationship("Paper", back_populates="analysis")
