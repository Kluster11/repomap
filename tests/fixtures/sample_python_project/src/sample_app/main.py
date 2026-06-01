import sample_app.utils
from sample_app import helpers


def main() -> str:
    # TODO: wire a real command
    return helpers.message(sample_app.utils.name())
