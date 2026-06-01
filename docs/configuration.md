# Configuration

RepoMap v0.1.0 is configured through CLI flags.

## Excluding Paths

RepoMap always skips common generated directories:

- `.git`
- `.venv`
- `venv`
- `node_modules`
- `dist`
- `build`
- `__pycache__`
- `.pytest_cache`

It also reads the root `.gitignore` file by default.

Add another exclude pattern with:

```bash
repomap scan . --exclude "examples/**"
```

Ignore `.gitignore` with:

```bash
repomap scan . --no-gitignore
```

## Limits

Limit scan depth:

```bash
repomap scan . --max-depth 4
```

Limit file count:

```bash
repomap scan . --max-files 5000
```
