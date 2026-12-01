from fastapi import FastAPI , HTTPException
from pydantic import BaseModel

from backend.ingestion.github import clone_repository
from backend.ingestion.scanner import scan_repository
from backend.indexer.code_index import build_code_index, save_code_index
from backend.indexer.search import(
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
        # 1. Clone the GitHub repository
        repository_path = clone_repository(request.url)

        # 2. Scan files and detect languages
        result = scan_repository(repository_path)

        # 3. Parse Python files and build the code index
        code_index = build_code_index(repository_path)

        # 4. Save the index
        index_path = os.path.join(
            repository_path,
            "code_index.json"
        )

        save_code_index(code_index, index_path)

        # 5. Calculate indexing statistics
        total_functions = sum(
            len(file_info["functions"])
            for file_info in code_index["files"]
        )

        total_classes = sum(
            len(file_info["classes"])
            for file_info in code_index["files"]
        )

        return {
            "status": "success",
            "repository_path": repository_path,
            "analysis": result,
            "indexing": {
                "python_files_indexed": len(code_index["files"]),
                "functions_found": total_functions,
                "classes_found": total_classes,
                "index_path": index_path,
            },
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Repository analysis failed: {str(e)}",
        )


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

    
