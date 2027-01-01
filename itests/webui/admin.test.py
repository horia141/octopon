"""Tests for the admin of an instance looking after its users."""

from collections.abc import Callable

from playwright.sync_api import Page, expect

from itests.helpers import (
    PASSWORD,
    create_organisation,
    fill,
    sign_in,
    sign_up_and_go_on,
    wait_for_hydration,
)


def _open_user(page: Page, address: str) -> None:
    page.get_by_role("link", name=address).click()
    expect(page.get_by_label("Email address")).to_have_value(address)


def _confirm(page: Page, action: str) -> None:
    page.get_by_role("button", name=action).click()
    page.get_by_role("dialog").get_by_role("button", name=action).click()


def test_an_admin_removes_one_user_and_makes_another_an_admin(
    page: Page, somebody_else: Callable[[], Page], admin_address: str
) -> None:
    """Who is removed is out at once, and who is made an admin finds the page."""
    trent, victor = somebody_else(), somebody_else()
    trent_address = sign_up_and_go_on(trent, "Trent")
    create_organisation(trent, "Looms")
    victor_address = sign_up_and_go_on(victor, "Victor")
    victor.get_by_role("button", name="Account").click()
    expect(victor.get_by_role("menuitem", name="Sign out")).to_be_visible()
    expect(victor.get_by_role("menuitem", name="Admin")).to_have_count(0)
    victor.goto("/app/admin")
    expect(victor.get_by_text("There is no such page")).to_be_visible()

    sign_in(page, admin_address)
    page.get_by_role("button", name="Account").click()
    page.get_by_role("menuitem", name="Admin").click()
    _open_user(page, trent_address)
    expect(page.get_by_label("Organisations")).to_have_value("1")
    _confirm(page, "Remove")
    expect(page).to_have_url("/app/admin")
    expect(page.get_by_role("link", name=trent_address)).to_have_count(0)
    _open_user(page, victor_address)
    _confirm(page, "Make an admin")
    expect(page.get_by_label("Role")).to_have_value("Admin")

    trent.reload()
    fill(trent, email_address=trent_address, password=PASSWORD)
    trent.get_by_role("button", name="Sign in").click()
    expect(trent.get_by_text("or the password is wrong")).to_be_visible()
    victor.reload()
    wait_for_hydration(victor)
    expect(victor.get_by_role("link", name=admin_address)).to_be_visible()
