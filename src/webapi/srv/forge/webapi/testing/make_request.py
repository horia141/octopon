"""Requests for tests."""

from starlette.requests import Request


def make_request(headers: dict[str, str]) -> Request:
    """A request with these headers, and nothing else."""
    raw = [(name.lower().encode(), value.encode()) for name, value in headers.items()]
    return Request({"type": "http", "headers": raw})
