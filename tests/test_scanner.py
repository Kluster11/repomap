from pathlib import Path

from repomap.models import ScanConfig
from repomap.scanner import collect_files, scan_repository

FIXTURE = Path(__file__).parent / "fixtures" / "sample_python_project"


def test_collect_files_excludes_common_directories(tmp_path: Path) -> None:
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "skip.js").write_text("console.log(1)", encoding="utf-8")
    (tmp_path / "keep.py").write_text("print('ok')", encoding="utf-8")

    files, _ = collect_files(ScanConfig(root=tmp_path, include_imports=False, include_todos=False))

    assert {file.relative_path for file in files} == {"keep.py"}


def test_scan_repository_builds_summary() -> None:
    report = scan_repository(ScanConfig(root=FIXTURE))
    relative_paths = {file.relative_path for file in report.files}

    assert "src/sample_app/main.py" in relative_paths
    assert "binary.bin" in relative_paths
    assert any(stat.language == "Python" for stat in report.language_stats)
    assert any(todo.tag == "TODO" for todo in report.todos)
    assert report.import_edges


def test_binary_file_has_zero_lines() -> None:
    files, _ = collect_files(ScanConfig(root=FIXTURE, include_imports=False, include_todos=False))
    binary = next(file for file in files if file.relative_path == "binary.bin")
    assert binary.is_binary
    assert binary.line_count == 0
