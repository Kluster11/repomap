"""Binary detection and line counting helpers."""

from __future__ import annotations

from pathlib import Path


def is_binary_file(path: Path, sample_size: int = 4096) -> bool:
    """Return True when a file appears to be binary."""
    try:
        sample = path.read_bytes()[:sample_size]
    except OSError:
        return True
    if not sample:
        return False
    if b"\x00" in sample:
        return True

    text_controls = {7, 8, 9, 10, 12, 13, 27}
    suspicious = sum(1 for byte in sample if byte < 32 and byte not in text_controls)
    return suspicious / len(sample) > 0.30


def count_lines(path: Path, is_binary: bool | None = None) -> int:
    """Count lines in a text file without requiring a specific encoding."""
    if is_binary if is_binary is not None else is_binary_file(path):
        return 0

    try:
        data = path.read_bytes()
    except OSError:
        return 0

    if not data:
        return 0
    lines = data.count(b"\n")
    if not data.endswith((b"\n", b"\r")):
        lines += 1
    return lines
