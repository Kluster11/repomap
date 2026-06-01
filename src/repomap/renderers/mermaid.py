"""Mermaid graph rendering."""

from __future__ import annotations

import re

from repomap.models import ImportEdge


def render_mermaid(edges: list[ImportEdge], max_edges: int = 100) -> str:
    lines = ["graph TD"]
    if not edges:
        return 'graph TD\n  empty["No internal Python imports found"]'

    node_ids: dict[str, str] = {}

    def node_id(module: str) -> str:
        if module not in node_ids:
            safe = re.sub(r"[^0-9A-Za-z_]", "_", module)
            node_ids[module] = f"n{len(node_ids) + 1}_{safe}"
        return node_ids[module]

    for edge in edges[:max_edges]:
        source = node_id(edge.source_module)
        target = node_id(edge.target_module)
        source_label = _escape_label(edge.source_module)
        target_label = _escape_label(edge.target_module)
        lines.append(f'  {source}["{source_label}"] --> {target}["{target_label}"]')

    if len(edges) > max_edges:
        lines.append(f'  more["{len(edges) - max_edges} more edges omitted"]')
    return "\n".join(lines)


def _escape_label(label: str) -> str:
    return label.replace("\\", "\\\\").replace('"', '\\"')
