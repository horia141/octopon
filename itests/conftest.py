"""What every browser test has: the `page` of Playwright, which knows where the web UI is."""

import os
from collections.abc import Callable, Iterator

import pytest
from playwright.sync_api import Browser, Page, expect

from itests.helpers import go_on, sign_in, sign_up, wait_for_hydration


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, object]) -> dict[str, object]:
    """So that a test only says the path, as in `page.goto("/")`."""
    return {**browser_context_args, "base_url": os.environ["WEBUI_URL"]}


@pytest.fixture(scope="session", autouse=True)
def admin(browser: Browser, browser_context_args: dict[str, object]) -> str | None:
    """The address of the admin, who signs up before any test makes a user.

    The first user of an instance is its admin, and an admin cannot close their account.
    So without this, what a test can do would depend on which one is first. There is
    none if somebody else was there before, which can only be on an instance that was up.
    """
    address = "admin@example.com"
    page: Page = browser.new_page(**browser_context_args)  # type: ignore[arg-type]
    try:
        sign_up(page, "Grace", address)
        after = page.get_by_text("Your recovery token")
        expect(after.or_(page.get_by_text("already"))).to_be_visible()
        if after.is_visible():
            go_on(page)
        else:
            sign_in(page, address)
        account = page.get_by_role("button", name="Account")
        # Going on loads another page, and the one before was alive already.
        expect(account).to_be_visible()
        wait_for_hydration(page)
        account.click()
        expect(page.get_by_role("menuitem", name="Sign out")).to_be_visible()
        if page.get_by_role("menuitem", name="Admin").is_visible():
            return address
        assert "ITEST_IS_NEW" not in os.environ, "The first user is not an admin"
        return None
    finally:
        page.close()


@pytest.fixture()
def admin_address(admin: str | None) -> str:
    """The address of the admin, for a test that needs one."""
    if admin is None:
        pytest.skip("Somebody else is the admin of this instance")
    return admin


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
