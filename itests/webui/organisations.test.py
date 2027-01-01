"""Tests for creating organisations, and switching between them."""

from collections.abc import Callable

from playwright.sync_api import Locator, Page, expect

from itests.helpers import (
    create_organisation,
    expect_apps,
    open_organisation,
    sign_up_and_go_on,
    wait_for_hydration,
)


def _switcher(page: Page, organisation: str) -> Locator:
    """What the menu starts with. The path at the top has the name too."""
    return page.get_by_role("navigation", name="Main").get_by_role(
        "button", name=organisation, exact=True
    )


def _expect_apps_of(page: Page, organisation: str) -> None:
    expect_apps(page)
    expect(_switcher(page, organisation)).to_be_visible()


def test_somebody_creates_organisations_and_switches_between_them(page: Page) -> None:
    """From having none, and back in the one they used last."""
    sign_up_and_go_on(page, "Erin")

    create_organisation(page)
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


def test_an_owner_changes_the_name_and_the_menu_has_it_at_once(page: Page) -> None:
    """Without loading the page again. It is saved when the field is left."""
    sign_up_and_go_on(page, "Erin")
    create_organisation(page, "Looms")
    open_organisation(page)

    name = page.get_by_role("textbox", name="Name", exact=True)
    name.fill("Difference Engines")
    page.keyboard.press("Enter")
    expect(_switcher(page, "Difference Engines")).to_be_visible()

    page.reload()
    expect(name).to_have_value("Difference Engines")


def test_an_organisation_does_not_exist_for_anybody_else(
    page: Page, somebody_else: Callable[[], Page]
) -> None:
    """Not at its address either, which says the same as one that nobody has."""
    sign_up_and_go_on(page, "Frank")
    create_organisation(page, "Secret Looms")
    _expect_apps_of(page, "Secret Looms")

    other = somebody_else()
    sign_up_and_go_on(other, "Grace")
    for address in (page.url, "/app/organisations/999999/apps"):
        other.goto(address)
        expect(other.get_by_text("There is no such organisation")).to_be_visible()
        expect(other.get_by_text("Secret Looms")).to_be_hidden()
