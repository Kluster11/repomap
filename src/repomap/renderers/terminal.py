"""Terminal rendering."""

from __future__ import annotations

from repomap.models import RepoMapReport


def render_terminal(report: RepoMapReport) -> str:
    total_lines = sum(file.line_count for file in report.files)
    lines = [
        "RepoMap Summary",
        f"Target: {report.root}",
        f"Files: {len(report.files):,}",
        f"Directories: {report.directories:,}",
        f"Lines: {total_lines:,}",
        "",
        "Language Breakdown",
        "Language             Files      Lines",
        "----------------  --------  ---------",
    ]
    for stat in report.language_stats:
        lines.append(f"{stat.language:<16}  {stat.files:>8,}  {stat.lines:>9,}")

    if report.todos:
        lines.extend(["", f"TODO-like comments: {len(report.todos):,}"])
    if report.import_edges:
        lines.extend(["", f"Python import edges: {len(report.import_edges):,}"])
    if report.warnings:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {warning}" for warning in report.warnings)
    return "\n".join(lines) + "\n"
