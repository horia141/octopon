"""Tests for creating organisations, and switching between them."""

import re

from playwright.sync_api import Browser, Locator, Page, expect

from itests.helpers import fill, sign_up_and_go_on, wait_for_hydration


def _switcher(page: Page, organisation: str) -> Locator:
    """What the menu starts with. The path at the top has the name too."""
    return page.get_by_role("navigation", name="Main").get_by_role(
        "button", name=organisation, exact=True
    )


def _expect_apps_of(page: Page, organisation: str) -> None:
    expect(page).to_have_url(re.compile(r"/app/organisations/\d+/apps$"))
    expect(_switcher(page, organisation)).to_be_visible()
    expect(page.get_by_text("There are no apps here yet")).to_be_visible()


def test_somebody_creates_organisations_and_switches_between_them(page: Page) -> None:
    """From having none, and back in the one they used last."""
    sign_up_and_go_on(page, "Erin")

    page.get_by_role("link", name="Create an organisation").click()
    fill(page, name="Analytical Engines")
    page.get_by_role("button", name="Create", exact=True).click()
    _expect_apps_of(page, "Analytical Engines")

    # The second without a mouse: `n` for something new, and `o` for an organisation.
    page.keyboard.press("n")
    page.keyboard.press("o")
    expect(page.get_by_label("Name", exact=True)).to_be_focused()
    page.keyboard.type("Looms")
    page.keyboard.press("Enter")
    _expect_apps_of(page, "Looms")

    _switcher(page, "Looms").click()
    page.get_by_role("menuitem", name="Analytical Engines").click()
    _expect_apps_of(page, "Analytical Engines")

    page.goto("/app")
    _expect_apps_of(page, "Analytical Engines")

    wait_for_hydration(page)
    _switcher(page, "Analytical Engines").click()
    page.get_by_role("menuitem", name="All organisations").click()
    page.get_by_role("link", name="Looms").click()
    _expect_apps_of(page, "Looms")


def test_an_organisation_does_not_exist_for_anybody_else(
    page: Page, browser: Browser, browser_context_args: dict[str, object]
) -> None:
    """Not at its address either, which says the same as one that nobody has."""
    sign_up_and_go_on(page, "Frank")
    page.get_by_role("link", name="Create an organisation").click()
    fill(page, name="Secret Looms")
    page.get_by_role("button", name="Create", exact=True).click()
    _expect_apps_of(page, "Secret Looms")

    other = browser.new_page(**browser_context_args)  # type: ignore[arg-type]
    sign_up_and_go_on(other, "Grace")
    for address in (page.url, "/app/organisations/999999/apps"):
        other.goto(address)
        expect(other.get_by_text("There is no such organisation")).to_be_visible()
        expect(other.get_by_text("Secret Looms")).to_be_hidden()
    other.close()
