from pathlib import Path

from repomap.models import ScanConfig
from repomap.scanner import collect_files

FIXTURE = Path(__file__).parent / "fixtures" / "sample_python_project"


def test_gitignore_excludes_files() -> None:
    files, _ = collect_files(ScanConfig(root=FIXTURE, include_imports=False, include_todos=False))
    relative_paths = {file.relative_path for file in files}
    assert "ignored.txt" not in relative_paths
    assert "ignored_dir/hidden.py" not in relative_paths


def test_no_gitignore_includes_ignored_files() -> None:
    files, _ = collect_files(
        ScanConfig(
            root=FIXTURE, respect_gitignore=False, include_imports=False, include_todos=False
        )
    )
    relative_paths = {file.relative_path for file in files}
    assert "ignored.txt" in relative_paths
