"""What every browser test has: the `page` of Playwright, which knows where the web UI is."""

import os

import pytest


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, object]) -> dict[str, object]:
    """So that a test only says the path, as in `page.goto("/")`."""
    return {**browser_context_args, "base_url": os.environ["WEBUI_URL"]}
