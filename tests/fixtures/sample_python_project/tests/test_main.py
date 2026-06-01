from sample_app.main import main


def test_main() -> None:
    assert "RepoMap" in main()
