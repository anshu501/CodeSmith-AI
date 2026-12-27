# CodeSmith AI

CodeSmithAI is a local AI codebase assistant. It uses FastAPI, a local Ollama server, Qwen 2.5 Coder and Nomic embeddings. No OpenAI API key or paid inference API is required.

## What this build does

1. Clone and analyze a Git repository.
2. Parse Python functions/classes/imports/calls and create a code index.
3. Build a local semantic index using Ollama embeddings.
4. Ask questions about the repository.
5. Investigate a reported bug using hybrid retrieval and available call relationships.
6. Generate a suggested unified diff.
7. Review and explicitly apply the diff after `git apply --check` succeeds.
8. Roll back an applied patch using its saved reverse patch.
9. Generate pytest code, review it, save it under the repository's `tests/` folder, and run it.
10. Review test output, exit code, and pass/fail status in the dashboard.

The browser dashboard is served at **http://127.0.0.1:8000/dashboard**. Swagger API documentation is at **http://127.0.0.1:8000/docs**.

## Requirements

- Windows 10/11 (the batch launcher is for Windows); Python 3.10+.
- Git installed and available on PATH.
- Ollama installed and running.
- Recommended models:

```powershell
ollama pull qwen2.5-coder:7b
ollama pull nomic-embed-text
```

## Start on Windows

1. Start the Ollama application. Check that `http://localhost:11434` is reachable.
2. Extract this ZIP to a normal writable folder (not inside a protected system directory).
3. Double-click `START_CODE_SMITH.bat`.
   - It creates `.venv` if needed.
   - Installs `requirements.txt`.
   - Starts FastAPI with Uvicorn.
4. Open **http://127.0.0.1:8000/dashboard**.

The first dependency installation requires an internet connection. If you prefer PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

If PowerShell blocks activation, run the batch file instead or use `.venv\Scripts\python.exe -m uvicorn backend.main:app --reload` after installing dependencies.

## Dashboard workflow

1. Paste a public Git repository URL and click **Analyze repository**.
2. Click **Build / refresh AI index**. This embeds the repository source through Ollama; it can take a while on a CPU-only laptop.
3. Describe the bug and optionally paste a traceback.
4. Click **Investigate bug** and review the evidence, source ranges and hypotheses.
5. Click **Propose a fix**. If the model returns a fenced `diff` block, it is placed in the patch editor automatically. Inspect it carefully; if it is incomplete, correct or paste a complete unified diff.
6. Click **Apply reviewed patch** only when you approve it. The server runs `git apply --check` before applying it and stores the patch under `.codesmith/patches/`.
7. Click **Rollback last patch** if you need to reverse that patch and the affected files have not been changed since.
8. Click **Generate tests**. Review the generated Python code in the test editor.
9. Click **Save reviewed tests** to save it under `tests/`.
10. Click **Run pytest** and review the output, exit code and pass/fail status.

## API workflow

- `POST /repositories/analyze` — body `{"url":"https://github.com/owner/repository"}`
- `POST /ai/index/{repository_id}`
- `POST /ai/investigate/{repository_id}` — body `{"description":"...","traceback":"","top_k":8}`
- `POST /ai/propose-fix/{repository_id}` — same request shape
- `POST /engineering/apply-patch/{repository_id}` — body `{"patch":"diff --git ..."}`
- `POST /engineering/rollback-patch/{repository_id}` — body `{"patch_id":"<id returned by apply>"}`
- `POST /ai/generate-tests/{repository_id}` — body `{"description":"...","test_framework":"pytest","top_k":8}`
- `POST /engineering/save-tests/{repository_id}` — body `{"content":"...python test code...","filename":"test_codesmith_generated.py"}`
- `POST /engineering/run-tests/{repository_id}` — body `{"test_path":"tests/test_codesmith_generated.py","timeout":120}`. Leave `test_path` empty to run the repository's full pytest suite.

## Safety and limitations

- **Review before applying.** The AI never applies a proposed patch automatically. Applying a patch is a separate explicit action. A Git pre-check is performed first, and a reverse patch is retained for rollback.
- **Test execution is not a security sandbox.** Pytest runs repository code as the same Windows user running CodeSmith AI. Tests can access local files and the network with that user's permissions. Only clone and run tests for repositories you trust. For untrusted code, use a disposable VM/container with restricted permissions instead.
- Test runs have a configurable timeout (10–300 seconds; dashboard default 120 seconds). The timeout does not make execution safe.
- Rollback can fail if files changed after patch application; inspect Git status and resolve manually if that happens.
- The structured AST/call index is strongest for Python. Other languages are chunked for semantic search but do not yet have equally complete call-graph analysis.
- The vector index is a local `semantic_index.json`; PostgreSQL/pgvector and GitHub PR creation are not included in this MVP.
- The dashboard is a lightweight local HTML interface, not a deployed multi-user product.

## Tests

Run:

```powershell
python -m pytest -q
```

The tests cover retrieval/indexer helpers, dashboard serving, patch validation/application/rollback, and generated-test file handling. Live Ollama generation and real GitHub cloning require your local services and are not part of the offline automated test suite.

## Configuration

Optional environment variables:

```powershell
$env:OLLAMA_BASE_URL = "http://localhost:11434"
$env:OLLAMA_CHAT_MODEL = "qwen2.5-coder:7b"
$env:OLLAMA_EMBED_MODEL = "nomic-embed-text"
$env:OLLAMA_TIMEOUT = "600"
```

Repositories are cloned into `repositories/` (excluded from Git by `.gitignore`). Do not commit private source code, tokens, credentials, virtual environments or generated local indexes.

