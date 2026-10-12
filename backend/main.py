from fastapi import FastAPI , HTTPException
from pydantic import BaseModel

from backend.ingestion.github import clone_repository
from backend.ingestion.scanner import scan_repository
from backend.indexer.code_index import build_code_index, save_code_index
from backend.indexer.search import (
    search_functions,
    search_classes,
    search_source_content,
)

import json 
import os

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
    
INDEX_PATH = "code_index.json"
REPOSITORY_PATH = "repositories/requests"


@app.get("/code/search")
def search_code(query: str):
    if not os.path.exists(INDEX_PATH):
        raise HTTPException(
            status_code=404,
            detail="Code index not found."
        )

    with open(INDEX_PATH, "r", encoding="utf-8") as file:
        code_index = json.load(file)

    return {
        "query": query,
        "functions": search_functions(code_index, query),
        "classes": search_classes(code_index, query),
    }


@app.get("/code/content-search")
def search_code_content(query: str):
    if not os.path.isdir(REPOSITORY_PATH):
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    results = search_source_content(REPOSITORY_PATH, query)

    return {
        "query": query,
        "total_matches": len(results),
        "results": results,
    }

    
