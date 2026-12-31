"""Tests for what is around every page of somebody who is signed in."""

from typing import Any

from playwright.sync_api import Browser, Page, Playwright, expect

from itests.helpers import (
    expect_signed_in,
    go_on,
    recovery_token,
    sign_up,
    wait_for_hydration,
)


def _sign_up_and_go_on(page: Page) -> str:
    address = sign_up(page, "Dora")
    recovery_token(page)
    go_on(page)
    expect(page.get_by_text("you are not in one yet")).to_be_visible()
    wait_for_hydration(page)
    return address


def test_somebody_finds_their_way_without_a_mouse(page: Page) -> None:
    """The keys, and the menu with Tab, up to signing out."""
    _sign_up_and_go_on(page)

    page.keyboard.press("/")
    keys = page.get_by_role("region", name="Keys that work now")
    expect(keys.get_by_text("this list")).to_be_visible()
    page.keyboard.press("Escape")
    expect(keys).to_be_hidden()

    page.keyboard.press("s")
    expect(page.get_by_text("type a label to click it")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.get_by_text("type a label to click it")).to_be_hidden()

    account = page.get_by_role("button", name="Account")
    for _ in range(20):
        page.keyboard.press("Tab")
        if account.evaluate("(button) => button === document.activeElement"):
            break
    expect(account).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("menuitem", name="Sign out")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("button", name="Sign in")).to_be_visible()


def test_the_menu_stays_as_wide_as_it_was_left(page: Page) -> None:
    """After loading the page again too."""
    _sign_up_and_go_on(page)

    page.get_by_role("button", name="Expand menu").click()
    page.reload()
    expect(page.get_by_role("button", name="Collapse menu")).to_be_visible()


def test_on_a_phone_the_menu_is_a_drawer(
    browser: Browser, playwright: Playwright, browser_context_args: dict[str, Any]
) -> None:
    """It is out of the way until somebody opens it."""
    phone = playwright.devices["iPhone 13"]
    page = browser.new_page(**{**browser_context_args, **phone})
    address = _sign_up_and_go_on(page)

    expect(page.get_by_role("button", name="Account")).to_be_hidden()
    page.get_by_role("button", name="Open the menu").click()
    expect_signed_in(page, address)
    page.close()
