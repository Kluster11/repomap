from pathlib import Path

from repomap.line_count import count_lines, is_binary_file


def test_count_lines(tmp_path: Path) -> None:
    file = tmp_path / "sample.txt"
    file.write_text("one\ntwo\nthree", encoding="utf-8")
    assert count_lines(file) == 3


def test_binary_detection(tmp_path: Path) -> None:
    file = tmp_path / "sample.bin"
    file.write_bytes(b"abc\x00def")
    assert is_binary_file(file)
    assert count_lines(file, True) == 0
