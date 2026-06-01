# Output Formats

RepoMap supports four output formats in v0.1.0.

## Terminal

```bash
repomap scan .
```

Prints a concise summary.

## Markdown

```bash
repomap scan . --format markdown --output REPO_MAP.md
```

Includes summary metrics, language breakdown, a tree, Mermaid import graph, TODO table, and largest files.

## JSON

```bash
repomap scan . --format json --output repomap.json
```

Emits the full report model as JSON.

## Mermaid

```bash
repomap graph . --output dependency.mmd
```

Emits a Mermaid `graph TD` document.
