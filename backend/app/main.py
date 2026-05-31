from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.routes.projects import router as projects_router
from app.routes.papers import router as papers_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="RAG-R2P Prototype API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(projects_router)
app.include_router(papers_router)
