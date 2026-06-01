from pathlib import Path

from repomap.models import ScanConfig
from repomap.renderers.markdown import render_markdown
from repomap.scanner import scan_repository

FIXTURE = Path(__file__).parent / "fixtures" / "sample_python_project"


def test_render_markdown_contains_required_sections() -> None:
    report = scan_repository(ScanConfig(root=FIXTURE))
    markdown = render_markdown(report)

    assert "# RepoMap Report" in markdown
    assert "## Summary" in markdown
    assert "## Language Breakdown" in markdown
    assert "```mermaid" in markdown
    assert "## TODO / FIXME" in markdown
    assert "## Largest Files" in markdown
