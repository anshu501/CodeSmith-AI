from fastapi import FastAPI , HTTPException
from pydantic import BaseModel

from backend.ingestion.github import clone_repository
from backend.ingestion.scanner import scan_repository

app = FastAPI(title = "Codesmith AI",
              description = "AI-powered software enginerring platform",
              version = "0.1.0")

class RepositoryRequest(BaseModel):
    url: str

@app.get("/")
def root():
    return {
        "name": "CodeSmith AI",
        "status": "running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

@app.post("/repositories/analyze")
def analyze_repository(request: RepositoryRequest):

    try:

        repository_path = clone_repository(request.url)

        result = scan_repository(repository_path)

        return {
            "status": "success",
            "repository_path": repository_path,
            "analysis": result
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
