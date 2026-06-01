from pathlib import Path

from repomap.import_graph import extract_import_edges
from repomap.models import ScanConfig
from repomap.scanner import collect_files

FIXTURE = Path(__file__).parent / "fixtures" / "sample_python_project"


def test_extract_import_edges() -> None:
    files, _ = collect_files(ScanConfig(root=FIXTURE, include_imports=False, include_todos=False))
    edges, warnings = extract_import_edges(FIXTURE, files)
    pairs = {(edge.source_module, edge.target_module) for edge in edges}

    assert ("sample_app.main", "sample_app.utils") in pairs
    assert ("sample_app.main", "sample_app.helpers") in pairs
    assert ("sample_app.helpers", "sample_app.utils") in pairs
    assert warnings == []
