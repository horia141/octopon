"""Tests for somebody looking after their account, and closing it."""

import re

from playwright.sync_api import Page, expect

from itests.helpers import (
    PASSWORD,
    create_organisation,
    fill,
    sign_up,
    sign_up_and_go_on,
    wait_for_hydration,
)


def _open_account(page: Page) -> None:
    page.get_by_role("button", name="Account").click()
    page.get_by_role("menuitem", name="Account").click()
    expect(page.get_by_text("Appearance")).to_be_visible()


def test_what_somebody_changes_about_themselves_stays(page: Page) -> None:
    """The colors change at once, and the server knows them the next time."""
    page.emulate_media(color_scheme="light")
    sign_up_and_go_on(page, "Laura")
    _open_account(page)
    html = page.locator("html")
    expect(html).to_have_attribute("data-color-scheme", "light")

    page.get_by_role("textbox", name="Name").fill("Laura P.")
    page.get_by_role("textbox", name="Name").press("Enter")
    expect(page.get_by_role("group", name="Name").get_by_text("Saved")).to_be_visible()
    page.get_by_role("combobox", name="Colors").click()
    page.get_by_role("option", name="Dark").click()
    expect(html).to_have_attribute("data-color-scheme", "dark")
    page.get_by_role("button", name="Expand menu").click()
    # The page and the menu show the same setting.
    expect(page.get_by_role("switch", name="Show words")).to_be_checked()

    page.reload()
    wait_for_hydration(page)
    expect(html).to_have_attribute("data-color-scheme", "dark")
    expect(page.get_by_role("button", name="Collapse menu")).to_be_visible()
    expect(page.get_by_role("textbox", name="Name")).to_have_value("Laura P.")


def test_whoever_closes_their_account_is_out_for_good(page: Page) -> None:
    """They cannot sign in, or sign up again. Their organisation goes with it."""
    address = sign_up_and_go_on(page, "Mallory")
    create_organisation(page, "Looms")
    _open_account(page)

    expect(page.get_by_text("go with your account: Looms.")).to_be_visible()
    page.get_by_role("button", name="Close the account…").click()
    page.get_by_role("dialog").get_by_role("button", name="Close it").click()

    expect(page).to_have_url(re.compile("/lifecycle/login/local/login"))
    fill(page, email_address=address, password=PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    expect(page.get_by_text("or the password is wrong")).to_be_visible()

    sign_up(page, "Mallory", address)
    expect(page.get_by_text("was closed")).to_be_visible()
