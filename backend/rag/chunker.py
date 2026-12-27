"""Create line-aware source chunks for repository retrieval."""
import os


IGNORED_DIRS = {
    ".git", ".venv", "venv", "env", "node_modules", "__pycache__",
    "dist", "build", ".idea", ".vscode"
}
SOURCE_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".c", ".h", ".cpp",
    ".hpp", ".go", ".rs", ".php", ".rb", ".swift", ".kt", ".sql",
    ".html", ".css", ".json", ".yaml", ".yml", ".toml", ".md"
}


def chunk_repository(repository_path, chunk_lines=100, overlap=15, max_file_bytes=500_000):
    chunks = []
    for current_root, dirs, files in os.walk(repository_path):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        for filename in files:
            full_path = os.path.join(current_root, filename)
            extension = os.path.splitext(filename)[1].lower()
            if extension not in SOURCE_EXTENSIONS:
                continue
            try:
                if os.path.getsize(full_path) > max_file_bytes:
                    continue
                with open(full_path, "r", encoding="utf-8", errors="replace") as handle:
                    lines = handle.readlines()
            except OSError:
                continue

            relative = os.path.relpath(full_path, repository_path).replace("\\\\", "/")
            start = 0
            while start < len(lines):
                end = min(start + chunk_lines, len(lines))
                content = "".join(lines[start:end]).strip()
                if content:
                    chunks.append({
                        "file": relative,
                        "start_line": start + 1,
                        "end_line": end,
                        "text": content,
                    })
                if end == len(lines):
                    break
                start = max(end - overlap, start + 1)
    return chunks
