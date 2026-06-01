"""Python import graph extraction."""

from __future__ import annotations

import ast
from pathlib import Path

from repomap.models import FileInfo, ImportEdge


def extract_import_edges(root: Path, files: list[FileInfo]) -> tuple[list[ImportEdge], list[str]]:
    """Extract internal Python import edges from scanned files."""
    python_files = [file for file in files if file.extension == ".py" and not file.is_binary]
    module_by_file = {
        file.relative_path: module_name_for(file.relative_path) for file in python_files
    }
    internal_modules = {module for module in module_by_file.values() if module}
    warnings: list[str] = []
    edges: set[ImportEdge] = set()

    for file in python_files:
        source_module = module_by_file[file.relative_path]
        if not source_module:
            continue
        try:
            tree = ast.parse(file.path.read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            tree = ast.parse(file.path.read_text(errors="ignore"))
        except SyntaxError as exc:
            warnings.append(f"Skipped {file.relative_path}: syntax error at line {exc.lineno}")
            continue
        except OSError as exc:
            warnings.append(f"Skipped {file.relative_path}: {exc}")
            continue

        for node in ast.walk(tree):
            for target in _targets_from_node(node, source_module):
                internal_target = _find_internal_target(target, internal_modules)
                if internal_target and internal_target != source_module:
                    edges.add(
                        ImportEdge(
                            source_module=source_module,
                            target_module=internal_target,
                            source_file=file.relative_path,
                            line=getattr(node, "lineno", 0),
                        )
                    )

    return sorted(
        edges, key=lambda edge: (edge.source_module, edge.target_module, edge.line)
    ), warnings


def module_name_for(relative_path: str) -> str:
    path = Path(relative_path)
    parts = list(path.with_suffix("").parts)
    if not parts:
        return ""
    if parts[0] == "src":
        parts = parts[1:]
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _targets_from_node(node: ast.AST, source_module: str) -> list[str]:
    if isinstance(node, ast.Import):
        return [name.name for name in node.names]

    if isinstance(node, ast.ImportFrom):
        base = node.module or ""
        if node.level:
            base = _resolve_relative_import(source_module, base, node.level)
        if not base and node.names:
            base = f"{source_module.rsplit('.', 1)[0]}.{node.names[0].name}"
        targets = [base] if base else []
        targets.extend(f"{base}.{name.name}" for name in node.names if base and name.name != "*")
        return targets

    return []


def _resolve_relative_import(source_module: str, module: str, level: int) -> str:
    package_parts = source_module.split(".")[:-1]
    if level > 1:
        package_parts = package_parts[: -(level - 1)]
    parts = package_parts + ([module] if module else [])
    return ".".join(part for part in parts if part)


def _find_internal_target(target: str, internal_modules: set[str]) -> str | None:
    if target in internal_modules:
        return target

    pieces = target.split(".")
    while len(pieces) > 1:
        pieces.pop()
        candidate = ".".join(pieces)
        if candidate in internal_modules:
            return candidate
    return None
