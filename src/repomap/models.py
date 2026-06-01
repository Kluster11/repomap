"""Shared dataclasses for RepoMap."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class ScanConfig:
    root: Path
    max_depth: int | None = None
    max_files: int | None = None
    respect_gitignore: bool = True
    exclude_patterns: list[str] = field(default_factory=list)
    include_imports: bool = True
    include_todos: bool = True


@dataclass(frozen=True)
class FileInfo:
    path: Path
    relative_path: str
    extension: str
    language: str
    size_bytes: int
    line_count: int
    is_binary: bool


@dataclass(frozen=True)
class LanguageStat:
    language: str
    files: int
    lines: int
    bytes: int


@dataclass(frozen=True)
class ImportEdge:
    source_module: str
    target_module: str
    source_file: str
    line: int


@dataclass(frozen=True)
class TodoItem:
    file: str
    line: int
    tag: str
    text: str


@dataclass(frozen=True)
class RepoMapReport:
    root: str
    generated_at: datetime
    files: list[FileInfo]
    language_stats: list[LanguageStat]
    import_edges: list[ImportEdge]
    todos: list[TodoItem]
    directories: int = 0
    warnings: list[str] = field(default_factory=list)
