"""Tests for changing an app with an agent, which here only pretends to do what it is told."""

import re
import uuid
from collections.abc import Callable

from playwright.sync_api import Page, expect

from itests.helpers import (
    create_app,
    create_organisation,
    invite,
    open_members,
    sign_up_and_go_on,
    sign_up_with_invite,
    wait_for_hydration,
)


def _start(page: Page, wish: str) -> None:
    """Start a quick edit in the app that is open."""
    page.get_by_role("link", name=re.compile("^Quick edits")).click()
    page.wait_for_url("**/quick-edits")
    page.locator("#leaf-panel").get_by_role("link", name="New").click()
    page.get_by_label("What should change?").fill(wish)
    page.get_by_role("button", name="Start").click()
    expect(page).to_have_url(re.compile(r"/quick-edits/\d+$"))


def _say(page: Page, field: str, text: str) -> None:
    page.get_by_role("textbox", name=field).fill(text)
    page.keyboard.press("Control+Enter")


def _expect_status(page: Page, status: str) -> None:
    expect(page.get_by_title("How far it is")).to_have_text(status, timeout=20_000)


def test_a_member_has_an_app_changed_and_accepts_that(page: Page) -> None:
    """They watch, stop it, tell it how to go on, go away, come back, and accept it."""
    sign_up_and_go_on(page, "Ivy")
    create_organisation(page)
    create_app(page, "Groceries")
    app = page.url
    _start(page, "Write the total, slowly")
    quick_edit = page.url

    # As it happens, without loading the page again.
    expect(page.get_by_text("I will only pretend to do this.")).to_be_visible()
    expect(page.get_by_text("Think, for the time number 20")).to_be_visible()
    _say(page, "Say something while it works", "And in red")
    expect(page.get_by_text("I heard this: And in red")).to_be_visible(timeout=20_000)
    page.get_by_role("button", name="Stop").click()
    _expect_status(page, "Paused")
    expect(page.get_by_text("Ivy stopped it")).to_be_visible()
    expect(page.get_by_role("button", name="Accept")).to_be_hidden()

    _say(page, "How should it go on?", "Ask me a question")
    blue = page.get_by_role("button", name="Blue")
    blue.click()
    expect(blue).to_be_hidden()
    page.goto(app)
    place = page.get_by_role("link", name=re.compile("^Quick edits"))
    expect(place).to_contain_text(re.compile("Waiting|Working|Ready"))

    page.goto(quick_edit)
    wait_for_hydration(page)
    _expect_status(page, "Ready")
    expect(page.get_by_text("It will be this color: Blue")).to_be_visible()
    changed = page.get_by_role("region", name="What changed in PRETEND.md")
    expect(changed).to_contain_text("+Ask me a question")

    page.get_by_role("button", name="Accept").click()
    _expect_status(page, "Accepted")
    page.get_by_role("link", name="a change in its history").click()
    expect(page.get_by_role("heading", name="Write the total, slowly")).to_be_visible()
    expect(changed).to_contain_text("+Ask me a question")
    page.goto(f"{app}/files/file/PRETEND.md")
    expect(page.get_by_role("region", name="Text")).to_contain_text("Ask me a question")


def test_all_members_see_the_same_one(
    page: Page, somebody_else: Callable[[], Page]
) -> None:
    """One starts it, and another one answers and discards it. They all see that happen."""
    sign_up_and_go_on(page, "Finn")
    create_organisation(page)
    create_app(page, "Groceries")
    app = page.url
    open_members(page)
    link = invite(page, f"zoe-{uuid.uuid4()}@example.com")
    member = somebody_else()
    sign_up_with_invite(member, link, "Zoe")

    page.goto(app)
    _start(page, "Ask me a question")
    _expect_status(page, "Has a question")
    member.goto(app)
    member.get_by_role("link", name=re.compile("^Quick edits Has a")).click()
    # There is one, so they are shown that.
    member.goto(f"{app}/quick-edits/new")
    expect(member).to_have_url(page.url)
    wait_for_hydration(member)
    _say(member, "Answer something else", "Green")

    expect(page.get_by_text("It will be this color: Green")).to_be_visible()
    _expect_status(page, "Ready")
    _expect_status(member, "Ready")
    member.get_by_role("button", name="Discard…").click()
    member.get_by_role("dialog").get_by_role("button", name="Discard").click()
    _expect_status(member, "Discarded")
    _expect_status(page, "Discarded")
    expect(page.get_by_text("It was discarded, and changed nothing.")).to_be_visible()
    expect(page.get_by_role("textbox", name="What else should change?")).to_be_hidden()
