"""Local patch and test workflow helpers.

Patch application is explicit and reversible. Test execution is limited to pytest
and should only be used with repositories the user trusts.
"""
from __future__ import annotations

import re
import subprocess
import sys
import uuid
from pathlib import Path


class WorkflowError(ValueError):
    pass


def _git(repo: Path, args: list[str], patch: str | None = None, timeout: int = 30):
    try:
        return subprocess.run(
            ["git", *args], cwd=str(repo), input=patch, text=True,
            capture_output=True, timeout=timeout, check=False,
        )
    except FileNotFoundError as exc:
        raise WorkflowError("Git is not installed or is not available on PATH.") from exc
    except subprocess.TimeoutExpired as exc:
        raise WorkflowError("Git operation timed out.") from exc


def validate_unified_diff(patch: str) -> list[str]:
    patch = (patch or "").strip()
    if not patch:
        raise WorkflowError("Paste a unified diff to apply.")
    if len(patch) > 1_000_000:
        raise WorkflowError("Patch is larger than the 1 MB safety limit.")
    if "GIT binary patch" in patch or "Binary files " in patch:
        raise WorkflowError("Binary patches are not supported.")

    def safe_path(value: str) -> str | None:
        value = value.strip().split("\t", 1)[0]
        if value == "/dev/null":
            return None
        if value.startswith(("a/", "b/")):
            value = value[2:]
        normalized = value.replace("\\", "/")
        if (not normalized or normalized.startswith("/")
                or re.match(r"^[A-Za-z]:", normalized)
                or ".." in normalized.split("/")):
            raise WorkflowError("Patch contains an unsafe file path.")
        if normalized == ".git" or normalized.startswith(".git/"):
            raise WorkflowError("Patches may not modify Git metadata.")
        return normalized

    paths, saw_header = [], False
    lines = patch.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("diff --git "):
            match = re.match(r"diff --git a/(.+) b/(.+)$", line)
            if not match:
                raise WorkflowError("Unrecognized diff header.")
            old, new = match.groups()
            safe_path("a/" + old)
            paths.append(safe_path("b/" + new))
            saw_header = True
        elif line.startswith("--- "):
            if index + 1 >= len(lines) or not lines[index + 1].startswith("+++ "):
                raise WorkflowError("Unified diff is missing its matching +++ file header.")
            old = safe_path(line[4:])
            new = safe_path(lines[index + 1][4:])
            if not saw_header:
                paths.extend(path for path in (old, new) if path)
                saw_header = True
    unique_paths = list(dict.fromkeys(path for path in paths if path))
    if not unique_paths:
        raise WorkflowError("No safe file paths found. Provide a complete unified diff.")
    return unique_paths


def apply_patch(repo_path: str, patch: str) -> dict:
    repo = Path(repo_path).resolve()
    if not (repo / ".git").exists():
        raise WorkflowError("Patch application requires a Git working tree.")
    paths = validate_unified_diff(patch)
    check = _git(repo, ["apply", "--check", "--whitespace=nowarn", "-"], patch)
    if check.returncode:
        raise WorkflowError("Patch check failed; no files were changed. " + (check.stderr or check.stdout).strip()[:1500])
    patch_id = uuid.uuid4().hex[:12]
    store = repo / ".codesmith" / "patches"
    store.mkdir(parents=True, exist_ok=True)
    patch_file = store / f"{patch_id}.patch"
    patch_file.write_text(patch.rstrip() + "\n", encoding="utf-8")
    applied = _git(repo, ["apply", "--whitespace=nowarn", "-"], patch)
    if applied.returncode:
        patch_file.unlink(missing_ok=True)
        raise WorkflowError("Patch application failed. " + (applied.stderr or applied.stdout).strip()[:1500])
    return {"patch_id": patch_id, "applied": True, "files_changed": paths,
            "backup_patch": str(patch_file.relative_to(repo)).replace("\\", "/"),
            "rollback_available": True}


def rollback_patch(repo_path: str, patch_id: str) -> dict:
    if not re.fullmatch(r"[a-f0-9]{12}", patch_id or ""):
        raise WorkflowError("Invalid patch ID.")
    repo = Path(repo_path).resolve()
    patch_file = repo / ".codesmith" / "patches" / f"{patch_id}.patch"
    if not patch_file.is_file():
        raise WorkflowError("Patch backup not found.")
    patch = patch_file.read_text(encoding="utf-8")
    check = _git(repo, ["apply", "--reverse", "--check", "-"], patch)
    if check.returncode:
        raise WorkflowError("Rollback check failed. Files may have changed since the patch was applied. " + (check.stderr or check.stdout).strip()[:1200])
    result = _git(repo, ["apply", "--reverse", "-"], patch)
    if result.returncode:
        raise WorkflowError("Rollback failed. " + (result.stderr or result.stdout).strip()[:1200])
    return {"patch_id": patch_id, "rolled_back": True}


def save_generated_test(repo_path: str, content: str, filename: str = "test_codesmith_generated.py") -> dict:
    repo = Path(repo_path).resolve()
    if not content or not content.strip():
        raise WorkflowError("Generated test content is empty.")
    if len(content) > 200_000:
        raise WorkflowError("Generated test content is too large.")
    if not re.fullmatch(r"test_[A-Za-z0-9_-]+\.py", filename):
        raise WorkflowError("Test filename must start with test_ and end with .py.")
    tests_dir = repo / "tests"
    tests_dir.mkdir(exist_ok=True)
    target = (tests_dir / filename).resolve()
    if target.parent != tests_dir.resolve():
        raise WorkflowError("Invalid test path.")
    if target.exists():
        stem = target.stem
        suffix = 2
        while (tests_dir / f"{stem}_{suffix}.py").exists():
            suffix += 1
        target = tests_dir / f"{stem}_{suffix}.py"
    # Models commonly wrap code in Markdown fences. Save the first Python code
    # block rather than accidentally writing explanatory Markdown into a .py file.
    fenced = re.findall(r"```(?:python|py)?\s*\n(.*?)```", content, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        content = fenced[0].strip()
    target.write_text(content.rstrip() + "\n", encoding="utf-8")
    return {"saved": True, "test_file": str(target.relative_to(repo)).replace("\\", "/")}


def run_pytest(repo_path: str, test_path: str | None = None, timeout: int = 120) -> dict:
    repo = Path(repo_path).resolve()
    if test_path:
        normalized = test_path.replace("\\", "/")
        if normalized.startswith("/") or ".." in normalized.split("/") or not normalized.endswith(".py"):
            raise WorkflowError("Test path must be a relative Python test file inside the repository.")
        target = (repo / normalized).resolve()
        if repo not in target.parents or not target.is_file():
            raise WorkflowError("Test file was not found inside this repository.")
        args = [sys.executable, "-m", "pytest", "-q", normalized]
    else:
        args = [sys.executable, "-m", "pytest", "-q"]
    try:
        result = subprocess.run(args, cwd=str(repo), text=True, capture_output=True,
                                timeout=max(10, min(int(timeout), 300)), check=False)
        output = (result.stdout or "") + ("\n" + result.stderr if result.stderr else "")
        return {"executed": True, "passed": result.returncode == 0,
                "exit_code": result.returncode, "command": " ".join(args),
                "output": output[-20000:], "warning": "Tests execute repository code. Only run tests from repositories you trust."}
    except subprocess.TimeoutExpired as exc:
        output = (exc.stdout or "") + ("\n" + exc.stderr if exc.stderr else "")
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        return {"executed": True, "passed": False, "timed_out": True,
                "command": " ".join(args), "output": str(output)[-20000:],
                "warning": "Test execution timed out. Repository tests execute code; only run trusted repositories."}
