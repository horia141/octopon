"""Reading what a program cannot do without."""

import os


def required_variable(name: str) -> str:
    """An environment variable that has to be there, and have something in it."""
    value = os.environ.get(name, "")
    if value == "":
        raise ValueError(f"{name} is not set")
    return value
