"""Tree rendering for scanned file lists."""

from __future__ import annotations

from collections import OrderedDict

from repomap.models import FileInfo

TreeNode = dict[str, "TreeNode | None"]


def render_tree(files: list[FileInfo], max_depth: int | None = 4, max_entries: int = 200) -> str:
    root: TreeNode = {}
    for file in sorted(files, key=lambda item: item.relative_path):
        parts = file.relative_path.split("/")
        current = root
        for index, part in enumerate(parts):
            if max_depth is not None and index >= max_depth:
                break
            if index == len(parts) - 1:
                current.setdefault(part, None)
            else:
                child = current.setdefault(f"{part}/", {})
                if child is not None:
                    current = child

    lines = ["."]
    count = 0

    def walk(node: TreeNode, prefix: str = "") -> None:
        nonlocal count
        if count >= max_entries:
            return
        ordered = OrderedDict(
            sorted(node.items(), key=lambda item: (item[1] is None, item[0].lower()))
        )
        entries = list(ordered.items())
        for index, (name, child) in enumerate(entries):
            if count >= max_entries:
                lines.append(f"{prefix}`-- ...")
                return
            is_last = index == len(entries) - 1
            connector = "`-- " if is_last else "|-- "
            lines.append(f"{prefix}{connector}{name}")
            count += 1
            if child:
                extension = "    " if is_last else "|   "
                walk(child, prefix + extension)

    walk(root)
    return "\n".join(lines)
