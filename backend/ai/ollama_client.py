"""Small dependency-free client for a locally running Ollama server."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OllamaError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url=None, timeout=None):
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.timeout = int(timeout or os.getenv("OLLAMA_TIMEOUT", "180"))
        self.chat_model = os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5-coder:7b")
        self.embedding_model = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

    def _post(self, endpoint, payload):
        body = json.dumps(payload).encode("utf-8")
        request = Request(
            f"{self.base_url}{endpoint}",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise OllamaError(f"Ollama returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise OllamaError(
                f"Cannot reach Ollama at {self.base_url}. Start Ollama and check that the model is installed. Details: {exc}"
            ) from exc

    def health(self):
        try:
            request = Request(f"{self.base_url}/api/tags", method="GET")
            with urlopen(request, timeout=8) as response:
                payload = json.loads(response.read().decode("utf-8"))
            return {"connected": True, "models": [m.get("name") for m in payload.get("models", [])]}
        except Exception as exc:
            return {"connected": False, "error": str(exc), "models": []}

    def embed(self, texts):
        if not texts:
            return []
        # Current Ollama API accepts a batch through /api/embed.
        result = self._post("/api/embed", {"model": self.embedding_model, "input": texts})
        vectors = result.get("embeddings")
        if not vectors or len(vectors) != len(texts):
            raise OllamaError("Ollama returned an unexpected embedding response.")
        return vectors

    def generate(self, prompt, system=None):
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        result = self._post("/api/chat", {
            "model": self.chat_model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.2, "num_ctx": 4096},
        })
        return result.get("message", {}).get("content", "").strip()
