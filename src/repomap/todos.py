"""TODO-style comment extraction."""

from __future__ import annotations

import re

from repomap.models import FileInfo, TodoItem

TODO_PATTERN = re.compile(r"\b(TODO|FIXME|NOTE|HACK)\b[:\-\s]*(.*)", re.IGNORECASE)


def extract_todos(files: list[FileInfo]) -> list[TodoItem]:
    items: list[TodoItem] = []
    for file in files:
        if file.is_binary:
            continue
        try:
            lines = file.path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            lines = file.path.read_text(errors="ignore").splitlines()
        except OSError:
            continue

        for number, line in enumerate(lines, start=1):
            match = TODO_PATTERN.search(line)
            if not match:
                continue
            items.append(
                TodoItem(
                    file=file.relative_path,
                    line=number,
                    tag=match.group(1).upper(),
                    text=match.group(2).strip(),
                )
            )
    return items
