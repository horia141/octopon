"""What every browser test has: the `page` of Playwright, which knows where the web UI is."""

import os
from collections.abc import Callable, Iterator

import pytest
from playwright.sync_api import Browser, Page


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, object]) -> dict[str, object]:
    """So that a test only says the path, as in `page.goto("/")`."""
    return {**browser_context_args, "base_url": os.environ["WEBUI_URL"]}


@pytest.fixture()
def somebody_else(
    browser: Browser, browser_context_args: dict[str, object]
) -> Iterator[Callable[[], Page]]:
    """Opens the browser of another person, each time that it is called."""
    pages: list[Page] = []

    def open_page() -> Page:
        pages.append(browser.new_page(**browser_context_args))  # type: ignore[arg-type]
        return pages[-1]

    yield open_page
    for page in pages:
        page.close()
