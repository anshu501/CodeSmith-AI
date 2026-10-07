import os
from collections import Counter


# Extensions that we currently recognize
LANGUAGE_EXTENSIONS = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".c": "C",
    ".h": "C/C++",
    ".hpp": "C++",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".html": "HTML",
    ".css": "CSS",
    ".sql": "SQL"
}


# Directories that should not be analyzed
IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    "__pycache__",
    "venv",
    ".venv",
    "env",
    ".idea",
    ".vscode"
}


def scan_repository(repository_path: str):

    files = []
    languages = Counter()
    directories = set()

    for root, dirs, filenames in os.walk(repository_path):

        # Prevent os.walk from entering ignored directories
        dirs[:] = [
            directory
            for directory in dirs
            if directory not in IGNORED_DIRECTORIES
        ]

        for directory in dirs:
            directories.add(
                os.path.relpath(
                    os.path.join(root, directory),
                    repository_path
                )
            )

        for filename in filenames:

            file_path = os.path.join(root, filename)

            relative_path = os.path.relpath(
                file_path,
                repository_path
            )

            files.append(relative_path)

            extension = os.path.splitext(filename)[1].lower()

            if extension in LANGUAGE_EXTENSIONS:
                language = LANGUAGE_EXTENSIONS[extension]
                languages[language] += 1

    return {
        "files": files,
        "file_count": len(files),
        "directory_count": len(directories),
        "languages": dict(languages)
    }