from pathlib import Path

from repomap.models import ScanConfig
from repomap.scanner import collect_files
from repomap.todos import extract_todos

FIXTURE = Path(__file__).parent / "fixtures" / "sample_python_project"


def test_extract_todos() -> None:
    files, _ = collect_files(ScanConfig(root=FIXTURE, include_imports=False, include_todos=False))
    todos = extract_todos(files)
    tags = {todo.tag for todo in todos}

    assert {"TODO", "FIXME", "NOTE"} <= tags
    assert all(todo.file != "binary.bin" for todo in todos)
