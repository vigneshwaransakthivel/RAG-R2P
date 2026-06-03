# RAG-R2P: Research-to-Project Decision Support System

RAG-R2P is a full-stack research intelligence system that helps users convert research papers into clear project direction. The system allows users to create a project idea, upload multiple research PDF papers, extract useful paper information, compare papers, calculate relevance, identify research gaps, and support evidence-based project planning.

This project is not just a basic PDF chatbot. It is designed as a decision-support system for students and early researchers who struggle to convert multiple research papers into a buildable project idea.

## Problem Statement

Students and researchers often collect many research papers for a project, but they face difficulties in:

- Understanding which papers are actually useful
- Comparing methods, datasets, results, and limitations
- Identifying research gaps
- Connecting paper evidence to project features
- Preparing literature review tables manually
- Turning research papers into a practical project direction

RAG-R2P solves this by analyzing uploaded research papers and generating structured, project-focused insights.

## Key Features

- Create and manage multiple research projects
- Upload multiple PDF research papers under each project
- Extract PDF text page-by-page using PyMuPDF
- Store project details, paper information, extracted text, and analysis results
- Extract useful paper details such as title, abstract, methodology, dataset, results, limitations, and future scope
- Compare multiple papers in a structured table
- Calculate relevance percentage between the research paper and project idea
- Identify research gaps from uploaded papers
- Recommend possible project features based on paper evidence
- Support research-to-project decision making
- Dark dashboard UI
- Persistent local database storage

## Main Modules

### 1. Project Workspace

Users can create and manage project ideas with details such as title, domain, problem statement, objective, and keywords.

### 2. Paper Upload and Processing

Users can upload multiple research paper PDFs. The backend extracts text from the papers and stores the extracted content for analysis.

### 3. Paper Information Extraction

The system extracts important details from each paper, including objective, methodology, dataset, results, limitations, and future scope.

### 4. Paper Comparison

Uploaded papers are compared in a structured format to help users understand differences in techniques, strengths, limitations, and usefulness.

### 5. Relevance Scoring

The system calculates how relevant each paper is to the user’s project idea using extracted content and project keywords.

### 6. Research Gap and Project Planning

The system helps identify missing areas across papers and supports project feature planning based on paper evidence.

## Tech Stack

### Backend

- FastAPI
- SQLAlchemy
- PyMuPDF
- SQLite
- Alembic-ready structure
- Python

### Frontend

- Next.js
- TypeScript
- Tailwind CSS

### Database

- SQLite by default for easy local prototype running
- Can be switched to PostgreSQL by changing `DATABASE_URL`

## Setup Instructions

### 1. Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
uvicorn app.main:app --reload

## Setup

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
uvicorn app.main:app --reload
```

Backend runs at:

```text
http://localhost:8000
http://localhost:8000/docs
```

### 2. Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at:

```text
http://localhost:3000
```

## Usage Flow

1. Open the frontend.
2. Create a project with title, domain, problem statement, objective, and keywords.
3. Open the project.
4. Upload research PDFs.
5. Click process if needed; the backend extracts text and analyses papers.
6. View paper analysis and comparison.
7. Close and reopen the website; data remains saved in the database.

## Current Limitations

- Uses simple rule-based extraction, not a powerful LLM.
- Uses SQLite by default for easy local testing.
- No login/register.
- No report export or chat in this prototype.
- Best works with text-based PDFs, not scanned image PDFs.
