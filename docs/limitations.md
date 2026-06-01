# Limitations

RepoMap v0.1.0 is intentionally small.

- Python is the only language with import graph support.
- External Python packages are ignored in the graph.
- Complex namespace package layouts may be simplified.
- JavaScript and TypeScript imports are counted as files but not graphed.
- RepoMap is not a security scanner.
- Generated reports can contain file paths and TODO text, so review them before publishing.
