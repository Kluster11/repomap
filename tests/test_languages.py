from pathlib import Path

from repomap.languages import detect_language


def test_detect_language_by_extension() -> None:
    assert detect_language(Path("app.py")) == "Python"
    assert detect_language(Path("README.md")) == "Markdown"
    assert detect_language(Path("config.yaml")) == "YAML"
    assert detect_language(Path("index.ts")) == "TypeScript"
    assert detect_language(Path("unknown.zzz")) == "Other"
