# RAG-R2P Prototype

RAG-R2P is a simple full-stack prototype for research paper analysis. The user creates a project idea, uploads research PDF papers, and the system extracts text, stores paper information, compares papers, and calculates relevance percentage against the user's idea.

## Features

- Create and manage multiple projects
- Upload multiple PDF research papers under each project
- Extract PDF text page-by-page using PyMuPDF
- Store projects, papers, extracted text, paper information, and relevance scores
- Extract useful paper info: title, abstract, methodology, dataset, results, limitations, future scope
- Compare papers in a table
- Calculate relevance percentage to the project idea
- Dark dashboard UI

## Tech Stack

Backend: FastAPI, SQLAlchemy, Alembic-ready structure, PyMuPDF
Frontend: Next.js, TypeScript, Tailwind CSS
Database: SQLite by default for easy prototype running. You can switch to PostgreSQL by changing `DATABASE_URL`.

## Folder Structure

```text
rag-r2p-prototype/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routes/
│   │   ├── services/
│   │   └── storage/
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/
│   └── package.json
├── .env.example
└── README.md
```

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
