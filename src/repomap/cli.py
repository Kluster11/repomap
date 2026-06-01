"""Command line interface for RepoMap."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable
from pathlib import Path

from repomap.models import ScanConfig
from repomap.renderers.json import render_json
from repomap.renderers.markdown import render_markdown
from repomap.renderers.mermaid import render_mermaid
from repomap.renderers.terminal import render_terminal
from repomap.scanner import scan_repository
from repomap.tree import render_tree

FORMAT_CHOICES = ("terminal", "markdown", "json", "mermaid")

try:
    import typer

    TYPER_AVAILABLE = True
except ImportError:
    typer = None  # type: ignore[assignment]
    TYPER_AVAILABLE = False


def make_config(
    path: Path,
    max_depth: int | None,
    max_files: int | None,
    respect_gitignore: bool,
    exclude: list[str],
    include_imports: bool,
    include_todos: bool,
) -> ScanConfig:
    return ScanConfig(
        root=path,
        max_depth=max_depth,
        max_files=max_files,
        respect_gitignore=respect_gitignore,
        exclude_patterns=exclude,
        include_imports=include_imports,
        include_todos=include_todos,
    )


def render_report(report_format: str, config: ScanConfig) -> str:
    report = scan_repository(config)
    if report_format == "terminal":
        return render_terminal(report)
    if report_format == "markdown":
        return render_markdown(report)
    if report_format == "json":
        return render_json(report) + "\n"
    if report_format == "mermaid":
        return render_mermaid(report.import_edges) + "\n"
    raise ValueError(f"Unsupported format: {report_format}")


def write_or_print(content: str, output: Path | None) -> None:
    if output is None:
        print(content, end="")
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")


def run_scan(
    path: Path,
    report_format: str,
    output: Path | None,
    max_depth: int | None,
    max_files: int | None,
    respect_gitignore: bool,
    exclude: list[str],
    include_imports: bool,
    include_todos: bool,
) -> None:
    config = make_config(
        path=path,
        max_depth=max_depth,
        max_files=max_files,
        respect_gitignore=respect_gitignore,
        exclude=exclude,
        include_imports=include_imports,
        include_todos=include_todos,
    )
    write_or_print(render_report(report_format, config), output)


def run_tree(
    path: Path,
    output: Path | None,
    max_depth: int | None,
    max_files: int | None,
    respect_gitignore: bool,
    exclude: list[str],
) -> None:
    config = make_config(path, max_depth, max_files, respect_gitignore, exclude, False, False)
    report = scan_repository(config)
    write_or_print(render_tree(report.files, max_depth=max_depth or 4) + "\n", output)


def run_graph(
    path: Path,
    output: Path | None,
    max_depth: int | None,
    max_files: int | None,
    respect_gitignore: bool,
    exclude: list[str],
) -> None:
    config = make_config(path, max_depth, max_files, respect_gitignore, exclude, True, False)
    report = scan_repository(config)
    write_or_print(render_mermaid(report.import_edges) + "\n", output)


def run_todos(
    path: Path,
    output: Path | None,
    max_depth: int | None,
    max_files: int | None,
    respect_gitignore: bool,
    exclude: list[str],
) -> None:
    config = make_config(path, max_depth, max_files, respect_gitignore, exclude, False, True)
    report = scan_repository(config)
    if not report.todos:
        content = "No TODO, FIXME, NOTE, or HACK comments found.\n"
    else:
        content = "\n".join(
            f"{item.file}:{item.line}: {item.tag}: {item.text}" for item in report.todos
        )
        content += "\n"
    write_or_print(content, output)


def run_stats(
    path: Path,
    output: Path | None,
    max_depth: int | None,
    max_files: int | None,
    respect_gitignore: bool,
    exclude: list[str],
) -> None:
    config = make_config(path, max_depth, max_files, respect_gitignore, exclude, False, False)
    report = scan_repository(config)
    lines = ["Language,Files,Lines,Bytes"]
    lines.extend(
        f"{stat.language},{stat.files},{stat.lines},{stat.bytes}" for stat in report.language_stats
    )
    write_or_print("\n".join(lines) + "\n", output)


if TYPER_AVAILABLE:
    app = typer.Typer(help="Create a local map of a codebase.")

    @app.command()
    def scan(
        path: Path = typer.Argument(Path("."), help="Project directory to scan."),
        format: str = typer.Option("terminal", "--format", help="Output format."),
        output: Path | None = typer.Option(None, "--output", "-o", help="Output file."),
        max_depth: int | None = typer.Option(None, "--max-depth", help="Traversal depth limit."),
        max_files: int | None = typer.Option(None, "--max-files", help="File count limit."),
        exclude: list[str] = typer.Option([], "--exclude", help="Extra exclude pattern."),
        respect_gitignore: bool = typer.Option(True, "--gitignore/--no-gitignore"),
        include_imports: bool = typer.Option(True, "--include-imports/--no-imports"),
        include_todos: bool = typer.Option(True, "--include-todos/--no-todos"),
    ) -> None:
        if format not in FORMAT_CHOICES:
            raise typer.BadParameter(f"format must be one of: {', '.join(FORMAT_CHOICES)}")
        run_scan(
            path,
            format,
            output,
            max_depth,
            max_files,
            respect_gitignore,
            exclude,
            include_imports,
            include_todos,
        )

    @app.command()
    def tree(
        path: Path = typer.Argument(Path(".")),
        output: Path | None = typer.Option(None, "--output", "-o"),
        max_depth: int | None = typer.Option(4, "--max-depth"),
        max_files: int | None = typer.Option(None, "--max-files"),
        exclude: list[str] = typer.Option([], "--exclude"),
        respect_gitignore: bool = typer.Option(True, "--gitignore/--no-gitignore"),
    ) -> None:
        run_tree(path, output, max_depth, max_files, respect_gitignore, exclude)

    @app.command()
    def stats(
        path: Path = typer.Argument(Path(".")),
        output: Path | None = typer.Option(None, "--output", "-o"),
        max_depth: int | None = typer.Option(None, "--max-depth"),
        max_files: int | None = typer.Option(None, "--max-files"),
        exclude: list[str] = typer.Option([], "--exclude"),
        respect_gitignore: bool = typer.Option(True, "--gitignore/--no-gitignore"),
    ) -> None:
        run_stats(path, output, max_depth, max_files, respect_gitignore, exclude)

    @app.command()
    def graph(
        path: Path = typer.Argument(Path(".")),
        output: Path | None = typer.Option(None, "--output", "-o"),
        max_depth: int | None = typer.Option(None, "--max-depth"),
        max_files: int | None = typer.Option(None, "--max-files"),
        exclude: list[str] = typer.Option([], "--exclude"),
        respect_gitignore: bool = typer.Option(True, "--gitignore/--no-gitignore"),
    ) -> None:
        run_graph(path, output, max_depth, max_files, respect_gitignore, exclude)

    @app.command()
    def todos(
        path: Path = typer.Argument(Path(".")),
        output: Path | None = typer.Option(None, "--output", "-o"),
        max_depth: int | None = typer.Option(None, "--max-depth"),
        max_files: int | None = typer.Option(None, "--max-files"),
        exclude: list[str] = typer.Option([], "--exclude"),
        respect_gitignore: bool = typer.Option(True, "--gitignore/--no-gitignore"),
    ) -> None:
        run_todos(path, output, max_depth, max_files, respect_gitignore, exclude)


def main(argv: Iterable[str] | None = None) -> None:
    if TYPER_AVAILABLE and argv is None:
        app()
        return
    _argparse_main(list(argv) if argv is not None else sys.argv[1:])


def _argparse_main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(
        prog="repomap", description="Create a local map of a codebase."
    )
    subparsers = parser.add_subparsers(dest="command")

    scan_parser = subparsers.add_parser("scan")
    _add_common_options(scan_parser)
    scan_parser.add_argument("path", nargs="?", default=".")
    scan_parser.add_argument("--format", choices=FORMAT_CHOICES, default="terminal")
    scan_parser.add_argument("--no-imports", action="store_true")
    scan_parser.add_argument("--include-imports", action="store_true")
    scan_parser.add_argument("--no-todos", action="store_true")
    scan_parser.add_argument("--include-todos", action="store_true")

    for name in ("tree", "stats", "graph", "todos"):
        command_parser = subparsers.add_parser(name)
        command_parser.add_argument("path", nargs="?", default=".")
        _add_common_options(command_parser)

    args = parser.parse_args(argv)
    if args.command is None:
        args.command = "scan"
        args.path = "."
        args.format = "terminal"
        args.output = None
        args.max_depth = None
        args.max_files = None
        args.exclude = []
        args.no_gitignore = False
        args.no_imports = False
        args.include_imports = False
        args.no_todos = False
        args.include_todos = False

    output = Path(args.output) if args.output else None
    path = Path(args.path)
    respect_gitignore = not args.no_gitignore
    try:
        if args.command == "scan":
            run_scan(
                path=path,
                report_format=args.format,
                output=output,
                max_depth=args.max_depth,
                max_files=args.max_files,
                respect_gitignore=respect_gitignore,
                exclude=args.exclude,
                include_imports=not args.no_imports,
                include_todos=not args.no_todos,
            )
        elif args.command == "tree":
            run_tree(path, output, args.max_depth, args.max_files, respect_gitignore, args.exclude)
        elif args.command == "stats":
            run_stats(path, output, args.max_depth, args.max_files, respect_gitignore, args.exclude)
        elif args.command == "graph":
            run_graph(path, output, args.max_depth, args.max_files, respect_gitignore, args.exclude)
        elif args.command == "todos":
            run_todos(path, output, args.max_depth, args.max_files, respect_gitignore, args.exclude)
    except (FileNotFoundError, NotADirectoryError) as exc:
        parser.error(str(exc))


def _add_common_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--output", "-o")
    parser.add_argument("--max-depth", type=int)
    parser.add_argument("--max-files", type=int)
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--no-gitignore", action="store_true")


if __name__ == "__main__":
    main()
