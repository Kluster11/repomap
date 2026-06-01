from .utils import name


def message(value: str | None = None) -> str:
    # NOTE: tiny fixture function
    return f"hello {value or name()}"
