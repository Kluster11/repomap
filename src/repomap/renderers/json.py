"""JSON rendering for RepoMap reports."""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from repomap.models import RepoMapReport


def render_json(report: RepoMapReport) -> str:
    return json.dumps(_convert(report), indent=2, sort_keys=True)


def _convert(value: Any) -> Any:
    if is_dataclass(value) and not isinstance(value, type):
        return _convert(asdict(value))
    if isinstance(value, dict):
        return {str(key): _convert(item) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [_convert(item) for item in value]
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    return value
