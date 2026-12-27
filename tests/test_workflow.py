import subprocess
from pathlib import Path

import pytest

from backend.engineering.workflow import (
    WorkflowError, apply_patch, rollback_patch, save_generated_test,
    validate_unified_diff,
)


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
    (repo / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "app.py"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-qm", "initial"], cwd=repo, check=True)
    return repo


def test_validate_diff_rejects_path_traversal():
    patch = "diff --git a/../outside b/../outside\n--- a/../outside\n+++ b/../outside\n"
    with pytest.raises(WorkflowError):
        validate_unified_diff(patch)


def test_apply_patch_and_rollback(tmp_path):
    repo = make_repo(tmp_path)
    patch = """diff --git a/app.py b/app.py
index 8a4f4a6..f6b4d3b 100644
--- a/app.py
+++ b/app.py
@@ -1 +1 @@
-VALUE = 1
+VALUE = 2
"""
    result = apply_patch(str(repo), patch)
    assert result["applied"] is True
    assert (repo / "app.py").read_text() == "VALUE = 2\n"
    rollback = rollback_patch(str(repo), result["patch_id"])
    assert rollback["rolled_back"] is True
    assert (repo / "app.py").read_text() == "VALUE = 1\n"


def test_save_generated_test_uses_tests_folder(tmp_path):
    repo = make_repo(tmp_path)
    result = save_generated_test(str(repo), "def test_example():\n    assert True\n")
    assert result["saved"] is True
    assert (repo / result["test_file"]).is_file()


def test_save_generated_test_rejects_bad_filename(tmp_path):
    repo = make_repo(tmp_path)
    with pytest.raises(WorkflowError):
        save_generated_test(str(repo), "print('x')", "../bad.py")


def test_run_pytest_reports_pass_and_failure(tmp_path):
    from backend.engineering.workflow import run_pytest

    repo = make_repo(tmp_path)
    (repo / "tests").mkdir()
    (repo / "tests" / "test_ok.py").write_text("def test_ok():\n    assert 2 + 2 == 4\n", encoding="utf-8")
    result = run_pytest(str(repo), "tests/test_ok.py", timeout=30)
    assert result["executed"] is True
    assert result["passed"] is True
    assert result["exit_code"] == 0
