from repomap.models import ImportEdge
from repomap.renderers.mermaid import render_mermaid


def test_render_mermaid_graph() -> None:
    graph = render_mermaid([ImportEdge("sample_app.main", "sample_app.utils", "main.py", 1)])

    assert graph.startswith("graph TD")
    assert "sample_app.main" in graph
    assert "-->" in graph


def test_render_empty_mermaid_graph() -> None:
    graph = render_mermaid([])

    assert "No internal Python imports found" in graph
