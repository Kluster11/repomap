from pathlib import Path

from repomap.cli import main

FIXTURE = Path(__file__).parent / "fixtures" / "sample_python_project"


def test_cli_scan_markdown_output(tmp_path: Path) -> None:
    output = tmp_path / "REPO_MAP.md"

    main(["scan", str(FIXTURE), "--format", "markdown", "--output", str(output)])

    assert output.exists()
    assert "# RepoMap Report" in output.read_text(encoding="utf-8")


def test_cli_graph_output(tmp_path: Path) -> None:
    output = tmp_path / "dependency.mmd"

    main(["graph", str(FIXTURE), "--output", str(output)])

    assert output.exists()
    assert output.read_text(encoding="utf-8").startswith("graph TD")


def test_cli_todos_output(tmp_path: Path) -> None:
    output = tmp_path / "todos.txt"

    main(["todos", str(FIXTURE), "--output", str(output)])

    content = output.read_text(encoding="utf-8")
    assert "TODO" in content
