"""Local JSON-backed vector index; no cloud service or paid API required."""
import json
import math
import os
from pathlib import Path

from backend.ai.ollama_client import OllamaClient


def _cosine(left, right):
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if not left_norm or not right_norm:
        return 0.0
    return dot / (left_norm * right_norm)


def index_repository(repository_path, client=None):
    client = client or OllamaClient()
    from backend.rag.chunker import chunk_repository
    chunks = chunk_repository(repository_path)
    if not chunks:
        raise ValueError("No supported source files were found to index.")
    vectors = []
    batch_size = 16
    for offset in range(0, len(chunks), batch_size):
        batch = chunks[offset:offset + batch_size]
        texts = [
            f"File: {item['file']}\\nLines: {item['start_line']}-{item['end_line']}\\n{item['text']}"
            for item in batch
        ]
        vectors.extend(client.embed(texts))
    index = {"embedding_model": client.embedding_model, "chunks": [
        {**chunk, "embedding": vector} for chunk, vector in zip(chunks, vectors)
    ]}
    output_path = Path(repository_path) / "semantic_index.json"
    output_path.write_text(json.dumps(index), encoding="utf-8")
    return {"chunks_indexed": len(chunks), "index_path": str(output_path),
            "embedding_model": client.embedding_model}


def retrieve(repository_path, question, top_k=5, client=None):
    client = client or OllamaClient()
    index_path = Path(repository_path) / "semantic_index.json"
    if not index_path.is_file():
        raise FileNotFoundError("Semantic index not found. Call POST /ai/index first.")
    index = json.loads(index_path.read_text(encoding="utf-8"))
    query_vector = client.embed([question])[0]
    scored = []
    for chunk in index.get("chunks", []):
        score = _cosine(query_vector, chunk.get("embedding", []))
        scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {"score": round(score, 4), "file": chunk["file"],
         "start_line": chunk["start_line"], "end_line": chunk["end_line"],
         "text": chunk["text"]}
        for score, chunk in scored[:max(1, min(top_k, 10))]
    ]
