import json
from pathlib import Path

from backend.rag.chunker import chunk_repository
from backend.rag.retriever import retrieve, _cosine


class FakeOllama:
    embedding_model = "fake-embed"

    def embed(self, texts):
        # A deterministic two-dimensional vector for tests only.
        return [[1.0, 0.0] if "function" in text.lower() or "question" in text.lower()
                else [0.0, 1.0] for text in texts]


def test_chunk_repository_returns_relative_line_ranges(tmp_path):
    source = tmp_path / "example.py"
    source.write_text("def hello():\\n    return 'hello'\\n", encoding="utf-8")
    chunks = chunk_repository(str(tmp_path), chunk_lines=1, overlap=0)
    assert chunks[0]["file"] == "example.py"
    assert chunks[0]["start_line"] == 1
    assert "def hello" in chunks[0]["text"]


def test_cosine_similarity():
    assert _cosine([1, 0], [1, 0]) == 1.0
    assert _cosine([1, 0], [0, 1]) == 0.0


def test_retrieve_ranks_relevant_chunk(tmp_path):
    index = {
        "chunks": [
            {"file": "a.py", "start_line": 1, "end_line": 2,
             "text": "function question handler", "embedding": [1.0, 0.0]},
            {"file": "b.py", "start_line": 1, "end_line": 2,
             "text": "unrelated class", "embedding": [0.0, 1.0]},
        ]
    }
    (tmp_path / "semantic_index.json").write_text(json.dumps(index), encoding="utf-8")
    results = retrieve(str(tmp_path), "question", client=FakeOllama())
    assert results[0]["file"] == "a.py"
    assert results[0]["score"] == 1.0
