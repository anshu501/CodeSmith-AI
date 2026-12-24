from fastapi import FastAPI , HTTPException
from pydantic import BaseModel

from backend.ingestion.github import clone_repository
from backend.ingestion.scanner import scan_repository
from backend.indexer.code_index import build_code_index, save_code_index
from backend.indexer.search import(
    search_functions,
    search_classes,
    search_source_content,
    find_references,
)
from backend.indexer.function_retriever import get_function_source
import json 
import os
import re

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
def search_code(repository_id: str, query: str):

    # Construct the selected repository's index path
    repository_path = os.path.join(
        "repositories",
        repository_id
    )

    index_path = os.path.join(
        repository_path,
        "code_index.json"
    )

    if not os.path.isdir(repository_path):
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    if not os.path.isfile(index_path):
        raise HTTPException(
            status_code=404,
            detail="Code index not found."
        )

    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repository_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid repository ID."
        )

    with open(index_path, "r", encoding="utf-8") as file:
        code_index = json.load(file)

    return {
        "repository": repository_id,
        "query": query,
        "functions": search_functions(code_index, query),
        "classes": search_classes(code_index, query)
    }


@app.get("/code/content-search")
def search_code_content(repository_id: str, query: str):

    repository_path = os.path.join(
        "repositories",
        repository_id
    )

    if not os.path.isdir(repository_path):
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repository_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid repository ID."
        )

    results = search_source_content(
        repository_path,
        query
    )

    return {
        "repository": repository_id,
        "query": query,
        "total_matches": len(results),
        "results": results
    }

@app.get("/code/function")
def retrieve_function(repository_id: str, function_name: str):

    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repository_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid repository ID."
        )

    repository_path = os.path.join(
        "repositories",
        repository_id
    )

    if not os.path.isdir(repository_path):
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    try:
        results = get_function_source(
            repository_path,
            function_name
        )

        if not results:
            raise HTTPException(
                status_code=404,
                detail="Function not found."
            )

        return {
            "repository": repository_id,
            "function_name": function_name,
            "total_matches": len(results),
            "results": results
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Code index not found."
        )


@app.get("/code/references")
def get_code_references(repository_id: str, function_name: str):

    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repository_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid repository ID."
        )

    repository_path = os.path.join(
        "repositories",
        repository_id
    )

    if not os.path.isdir(repository_path):
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    results = find_references(
        repository_path,
        function_name
    )

    return {
        "repository": repository_id,
        "function_name": function_name,
        "total_references": len(results),
        "references": results
    }
