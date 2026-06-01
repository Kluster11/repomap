"""Minimal .gitignore support with optional pathspec acceleration."""

from __future__ import annotations

from fnmatch import fnmatch
from pathlib import Path
from typing import Protocol


class Matcher(Protocol):
    def match(self, relative_path: str, is_dir: bool = False) -> bool:
        """Return True if a path should be ignored."""


class EmptyMatcher:
    def match(self, relative_path: str, is_dir: bool = False) -> bool:
        return False


class PathSpecMatcher:
    def __init__(self, patterns: list[str]) -> None:
        from pathspec import PathSpec

        self._spec = PathSpec.from_lines("gitignore", patterns)

    def match(self, relative_path: str, is_dir: bool = False) -> bool:
        candidate = normalize_path(relative_path)
        if is_dir and not candidate.endswith("/"):
            candidate = f"{candidate}/"
        return bool(self._spec.match_file(candidate))


class FallbackMatcher:
    """A small gitignore-like matcher used when pathspec is unavailable."""

    def __init__(self, patterns: list[str]) -> None:
        self.patterns = [pattern.strip() for pattern in patterns if _is_real_pattern(pattern)]

    def match(self, relative_path: str, is_dir: bool = False) -> bool:
        relative_path = normalize_path(relative_path)
        path_for_dir = (
            f"{relative_path}/" if is_dir and not relative_path.endswith("/") else relative_path
        )
        name = relative_path.rstrip("/").split("/")[-1]

        matched = False
        for pattern in self.patterns:
            negated = pattern.startswith("!")
            raw_pattern = pattern[1:] if negated else pattern
            raw_pattern = raw_pattern.strip()
            if not raw_pattern:
                continue
            if _fallback_pattern_matches(raw_pattern, relative_path, path_for_dir, name):
                matched = not negated
        return matched


def normalize_path(path: str) -> str:
    return path.replace("\\", "/").lstrip("./")


def read_gitignore(root: Path) -> list[str]:
    gitignore = root / ".gitignore"
    if not gitignore.exists():
        return []
    try:
        return gitignore.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return gitignore.read_text(errors="ignore").splitlines()


def build_matcher(root: Path, respect_gitignore: bool, extra_patterns: list[str]) -> Matcher:
    patterns: list[str] = []
    if respect_gitignore:
        patterns.extend(read_gitignore(root))
    patterns.extend(extra_patterns)

    patterns = [pattern for pattern in patterns if _is_real_pattern(pattern)]
    if not patterns:
        return EmptyMatcher()

    try:
        return PathSpecMatcher(patterns)
    except ImportError:
        return FallbackMatcher(patterns)


def _is_real_pattern(pattern: str) -> bool:
    stripped = pattern.strip()
    return bool(stripped) and not stripped.startswith("#")


def _fallback_pattern_matches(
    pattern: str, relative_path: str, path_for_dir: str, name: str
) -> bool:
    pattern = normalize_path(pattern)
    if pattern.endswith("/"):
        directory_pattern = pattern.rstrip("/")
        return relative_path == directory_pattern or relative_path.startswith(
            f"{directory_pattern}/"
        )

    if pattern.startswith("/"):
        return fnmatch(relative_path, pattern.lstrip("/"))

    if "/" not in pattern:
        return fnmatch(name, pattern) or fnmatch(relative_path, pattern)

    return fnmatch(relative_path, pattern) or fnmatch(path_for_dir, pattern)
