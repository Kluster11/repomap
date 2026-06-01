"""Language detection and language statistics."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from repomap.models import FileInfo, LanguageStat

FILENAME_LANGUAGES = {
    "dockerfile": "Dockerfile",
    "makefile": "Make",
    "rakefile": "Ruby",
    "gemfile": "Ruby",
    "justfile": "Just",
}

EXTENSION_LANGUAGES = {
    ".bat": "Batch",
    ".c": "C",
    ".cc": "C++",
    ".cfg": "Config",
    ".clj": "Clojure",
    ".cpp": "C++",
    ".cs": "C#",
    ".css": "CSS",
    ".csv": "CSV",
    ".go": "Go",
    ".h": "C/C++ Header",
    ".hpp": "C++ Header",
    ".html": "HTML",
    ".ini": "Config",
    ".java": "Java",
    ".js": "JavaScript",
    ".json": "JSON",
    ".jsx": "JavaScript JSX",
    ".kt": "Kotlin",
    ".lua": "Lua",
    ".md": "Markdown",
    ".mjs": "JavaScript",
    ".php": "PHP",
    ".ps1": "PowerShell",
    ".py": "Python",
    ".rb": "Ruby",
    ".rs": "Rust",
    ".sh": "Shell",
    ".sql": "SQL",
    ".svelte": "Svelte",
    ".swift": "Swift",
    ".toml": "TOML",
    ".ts": "TypeScript",
    ".tsx": "TypeScript TSX",
    ".txt": "Text",
    ".vue": "Vue",
    ".xml": "XML",
    ".yaml": "YAML",
    ".yml": "YAML",
}


def detect_language(path: Path) -> str:
    """Detect a broad language name from a path."""
    name = path.name.lower()
    if name in FILENAME_LANGUAGES:
        return FILENAME_LANGUAGES[name]
    return EXTENSION_LANGUAGES.get(path.suffix.lower(), "Other")


def build_language_stats(files: list[FileInfo]) -> list[LanguageStat]:
    """Aggregate file, line, and byte counts by language."""
    totals: dict[str, dict[str, int]] = defaultdict(lambda: {"files": 0, "lines": 0, "bytes": 0})
    for file in files:
        item = totals[file.language]
        item["files"] += 1
        item["lines"] += file.line_count
        item["bytes"] += file.size_bytes

    stats = [
        LanguageStat(
            language=language, files=values["files"], lines=values["lines"], bytes=values["bytes"]
        )
        for language, values in totals.items()
    ]
    return sorted(stats, key=lambda stat: (-stat.lines, -stat.files, stat.language.lower()))
