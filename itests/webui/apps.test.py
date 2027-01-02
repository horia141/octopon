"""Tests for the apps of an organisation, what they are made of, and who gets to see them."""

import re
import uuid
from collections.abc import Callable

from playwright.sync_api import Page, expect

from itests.helpers import (
    create_organisation,
    invite,
    open_members,
    sign_up_and_go_on,
    sign_up_with_invite,
    wait_for_hydration,
)


def _create_app(page: Page, name: str) -> None:
    """Without a mouse: `n` for something new, and `a` for an app.

    It starts from the first of the templates. None is picked, so nothing happens without.
    """
    page.keyboard.press("n")
    page.keyboard.press("a")
    expect(page.get_by_label("Name", exact=True)).to_be_focused()
    page.keyboard.type(name)
    page.keyboard.press("Enter")
    template = page.get_by_role("radio", name="Command line program")
    expect(page.get_by_text("Pick what the app starts from")).to_be_visible()
    # The form takes nothing until the page is done with the answer.
    expect(template).to_be_enabled()
    page.keyboard.press("Tab")
    page.keyboard.press("Tab")
    page.keyboard.press("Space")
    expect(template).to_be_checked()
    page.keyboard.press("Enter")
    expect(page).to_have_url(re.compile(r"/apps/\d+$"))
    expect(page.get_by_role("textbox", name="Name")).to_have_value(name)
    expect(page.get_by_label("Made from")).to_have_value(
        re.compile("^Command line program, version")
    )
    expect(page.get_by_text("not ready")).to_be_hidden()


def _in_the_list(page: Page, name: str) -> None:
    expect(page.get_by_role("link", name=re.compile(f"^{name}"))).to_be_visible()


def _show(page: Page, which: str) -> None:
    page.get_by_role("combobox", name="Show").click()
    page.get_by_role("option", name=which).click()


def _pick_from_menu(page: Page, entry: str) -> None:
    """From the menu of the app, and not that of the list beside it."""
    page.locator("#branch-panel").get_by_role("button", name="Menu").click()
    page.get_by_role("menuitem", name=entry).click()


def test_only_who_is_in_the_organisation_sees_its_app(
    page: Page, somebody_else: Callable[[], Page]
) -> None:
    """A second person joins and sees it. A third, with one of their own, does not."""
    sign_up_and_go_on(page, "Leo")
    create_organisation(page)
    _create_app(page, "Groceries")
    app = page.url

    open_members(page)
    link = invite(page, f"mia-{uuid.uuid4()}@example.com")
    member = somebody_else()
    sign_up_with_invite(member, link, "Mia")
    member.get_by_role("link", name=re.compile("^Groceries")).click()
    expect(member).to_have_url(app)
    expect(member.get_by_role("textbox", name="Name")).to_have_value("Groceries")

    stranger = somebody_else()
    sign_up_and_go_on(stranger, "Nora")
    create_organisation(stranger, "Looms")
    # The app of others is not in their organisation either.
    for address in (
        app,
        f"{app}/files",
        f"{app}/files/file/README.md",
        f"{app}/history",
        re.sub(r"/apps$", f"/apps/{app.split('/')[-1]}", stranger.url),
    ):
        stranger.goto(address)
        expect(stranger.get_by_text("There is no such")).to_be_visible()
        expect(stranger.get_by_text("Groceries")).to_be_hidden()


def test_a_member_looks_through_the_files(page: Page) -> None:
    """Folders open in the same column, and a file beside it, each at its own address."""
    sign_up_and_go_on(page, "Iris")
    create_organisation(page)
    _create_app(page, "Groceries")

    page.get_by_role("link", name="Files").click()
    page.get_by_role("link", name="Folder src").click()
    expect(page.get_by_role("link", name="README.md")).to_be_hidden()
    page.get_by_role("navigation", name="Folder").get_by_role(
        "link", name="Top"
    ).click()
    page.get_by_role("link", name="File README.md").click()
    text = page.get_by_role("region", name="Text")
    expect(text).to_contain_text("# Groceries")

    # As another member gets it who was sent the address.
    page.reload()
    wait_for_hydration(page)
    expect(text).to_contain_text("# Groceries")
    expect(page.get_by_role("link", name="Folder src")).to_be_visible()
    page.goto(re.sub(r"README\.md$", "nothing%20%231.md", page.url))
    expect(page.get_by_text("There is no such file")).to_be_visible()


def test_a_member_looks_through_the_history(page: Page) -> None:
    """A new app has one change, which added all its files."""
    sign_up_and_go_on(page, "Hugo")
    create_organisation(page)
    _create_app(page, "Groceries")

    page.get_by_role("link", name="History").click()
    page.get_by_role("link", name=re.compile("^Start from")).click()
    readme = page.get_by_role("region", name="What changed in README.md", exact=True)
    expect(readme).to_contain_text("+# Groceries")
    expect(page.get_by_text("README.md added", exact=True)).to_be_visible()

    page.reload()
    wait_for_hydration(page)
    expect(readme).to_contain_text("+# Groceries")
    page.goto(re.sub("[0-9a-f]{40}$", "0" * 40, page.url))
    expect(page.get_by_text("There is no such change")).to_be_visible()


def test_an_app_is_renamed_archived_restored_and_deleted(page: Page) -> None:
    """Its name saves itself, and only the last of these asks first."""
    sign_up_and_go_on(page, "Oscar")
    create_organisation(page)
    _create_app(page, "Groceries")

    page.get_by_role("textbox", name="Name").fill("Shopping")
    page.get_by_role("textbox", name="Name").press("Enter")
    expect(
        page.locator("[data-inline-row=name][data-inline-saved-count='1']")
    ).to_be_visible()
    page.reload()
    wait_for_hydration(page)
    _in_the_list(page, "Shopping")

    _pick_from_menu(page, "Archive")
    expect(page.get_by_text("All the apps here are archived.")).to_be_visible()

    _show(page, "Archived")
    page.get_by_role("link", name="Shopping").click()
    page.get_by_role("button", name="Restore").click()
    expect(page.get_by_role("textbox", name="Name")).to_be_enabled()

    _pick_from_menu(page, "Archive")
    _show(page, "Archived")
    page.get_by_role("link", name="Shopping").click()
    _pick_from_menu(page, "Delete permanently…")
    delete = page.get_by_role("dialog").get_by_role("button", name="Delete")
    expect(delete).to_be_disabled()
    page.keyboard.type("Shopping")
    delete.click()
    expect(page.get_by_text("There are no apps here yet")).to_be_visible()
