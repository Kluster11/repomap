"""Repository scanning orchestration."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

from repomap.gitignore import build_matcher, normalize_path
from repomap.import_graph import extract_import_edges
from repomap.languages import build_language_stats, detect_language
from repomap.line_count import count_lines, is_binary_file
from repomap.models import FileInfo, ImportEdge, RepoMapReport, ScanConfig, TodoItem
from repomap.todos import extract_todos

DEFAULT_EXCLUDED_DIRS = {
    ".git",
    ".hg",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "venv",
}


def scan_repository(config: ScanConfig) -> RepoMapReport:
    root = config.root.expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path does not exist: {config.root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {config.root}")

    files, directories = collect_files(config)
    warnings: list[str] = []
    import_edges: list[ImportEdge] = []
    todos: list[TodoItem] = []

    if config.include_imports:
        import_edges, import_warnings = extract_import_edges(root, files)
        warnings.extend(import_warnings)

    if config.include_todos:
        todos = extract_todos(files)

    return RepoMapReport(
        root=str(root),
        generated_at=datetime.now(timezone.utc),
        files=files,
        language_stats=build_language_stats(files),
        import_edges=import_edges,
        todos=todos,
        directories=directories,
        warnings=warnings,
    )


def collect_files(config: ScanConfig) -> tuple[list[FileInfo], int]:
    root = config.root.expanduser().resolve()
    matcher = build_matcher(root, config.respect_gitignore, config.exclude_patterns)
    files: list[FileInfo] = []
    directory_count = 0

    for current_dir, dir_names, file_names in os.walk(root):
        current_path = Path(current_dir)
        relative_dir = _relative(current_path, root)
        depth = 0 if not relative_dir else len(relative_dir.split("/"))

        if config.max_depth is not None and depth >= config.max_depth:
            dir_names[:] = []

        kept_dirs = []
        for name in sorted(dir_names):
            directory = current_path / name
            relative_path = _relative(directory, root)
            if name in DEFAULT_EXCLUDED_DIRS:
                continue
            if matcher.match(relative_path, is_dir=True):
                continue
            kept_dirs.append(name)
        dir_names[:] = kept_dirs
        directory_count += len(kept_dirs)

        for file_name in sorted(file_names):
            path = current_path / file_name
            relative_path = _relative(path, root)
            if matcher.match(relative_path):
                continue
            if config.max_files is not None and len(files) >= config.max_files:
                return files, directory_count
            files.append(_file_info(path, relative_path))

    return files, directory_count


def _file_info(path: Path, relative_path: str) -> FileInfo:
    try:
        size = path.stat().st_size
    except OSError:
        size = 0
    binary = is_binary_file(path)
    return FileInfo(
        path=path,
        relative_path=relative_path,
        extension=path.suffix.lower(),
        language=detect_language(path),
        size_bytes=size,
        line_count=count_lines(path, binary),
        is_binary=binary,
    )


def _relative(path: Path, root: Path) -> str:
    if path == root:
        return ""
    return normalize_path(path.relative_to(root).as_posix())
