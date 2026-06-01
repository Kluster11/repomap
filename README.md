# RepoMap

RepoMap creates a local map of your codebase: structure, language stats, Python imports, TODOs, and Markdown/Mermaid reports.

It is offline-first, does not require API tokens or accounts, and only reads the local directory you choose.

## Features

- Scans a local project directory
- Respects `.gitignore` by default
- Skips common generated directories such as `.git`, `.venv`, `node_modules`, `dist`, `build`, and `__pycache__`
- Counts files and lines by language
- Extracts `TODO`, `FIXME`, `NOTE`, and `HACK` comments
- Builds a lightweight Python import graph
- Generates Markdown, Mermaid, JSON, and terminal output

## Installation

RepoMap is not published to PyPI yet. Install it from this repository:

```bash
git clone https://github.com/Kluster11/repomap.git
cd repomap
python -m pip install -e .
```

Install with development tools when you want to run tests, linting, and type checks:

```bash
python -m pip install -e ".[dev]"
```

## Quick Start

Generate a Markdown report for the current repository:

```bash
repomap scan . --format markdown --output REPO_MAP.md
```

Print a terminal summary:

```bash
repomap scan .
```

Generate only the Mermaid dependency graph:

```bash
repomap graph . --output dependency.mmd
```

List TODO-style comments:

```bash
repomap todos .
```

## CLI Reference

```bash
repomap scan PATH [--format terminal|markdown|json|mermaid] [--output FILE]
repomap tree PATH [--output FILE]
repomap stats PATH [--output FILE]
repomap graph PATH [--output FILE]
repomap todos PATH [--output FILE]
```

Common options:

- `--max-depth N`: limit traversal depth
- `--max-files N`: stop after N files
- `--exclude PATTERN`: add a gitignore-style exclude pattern
- `--no-gitignore`: ignore `.gitignore`
- `--no-imports`: omit Python import analysis from `scan`
- `--no-todos`: omit TODO extraction from `scan`

Examples:

```bash
repomap scan . --format json --output repomap.json
repomap tree . --max-depth 3
repomap stats . --output language-stats.csv
repomap graph . --exclude "examples/**" --output dependency.mmd
repomap todos . --no-gitignore
```

## Example Output

See [examples/REPO_MAP.md](examples/REPO_MAP.md).

Generated Markdown reports include a summary table, language breakdown, a tree, a Mermaid graph, TODO-style comments, and largest files:

````markdown
## Summary

| Metric | Value |
|---|---:|
| Files | 24 |
| Directories | 8 |
| Lines | 1,420 |
| Languages | Python, Markdown, TOML, YAML |

## Python Import Map

```mermaid
graph TD
  n1["repomap.cli"] --> n2["repomap.scanner"]
  n2["repomap.scanner"] --> n3["repomap.import_graph"]
```
````

## Privacy

RepoMap does not call external APIs, ask for credentials, or send code over the network. It reads only the local path you pass to the command.

Generated reports may include file names, paths, and TODO text. Review a report before publishing it.

RepoMap is not a secret scanner and does not guarantee that private keys or credentials will be detected.

## Limitations

- Python is the only language with import graph support in v0.1.0.
- Python import graphs focus on internal modules and omit external packages.
- `.gitignore` support is based on the root `.gitignore` file.
- TypeScript path aliases and complex build-system module resolution are not resolved.
- Mermaid graphs can become dense on large repositories.

## Roadmap

- HTML single-file reports
- JavaScript and TypeScript import analysis
- `.repomap.toml` configuration
- Rust and Go import analysis
- Graph filtering controls

## License

MIT
