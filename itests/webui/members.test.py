"""Tests for inviting others to an organisation, and what they can do there."""

import re
import uuid
from collections.abc import Iterator

import pytest
from playwright.sync_api import Browser, Page, expect

from itests.helpers import (
    PASSWORD,
    fill,
    go_on,
    recovery_token,
    sign_out,
    sign_up_and_go_on,
    wait_for_hydration,
)


@pytest.fixture()
def other(browser: Browser, browser_context_args: dict[str, object]) -> Iterator[Page]:
    """The browser of somebody else."""
    page = browser.new_page(**browser_context_args)  # type: ignore[arg-type]
    yield page
    page.close()


def _create_organisation(page: Page) -> None:
    page.get_by_role("link", name="Create an organisation").click()
    fill(page, name="Analytical Engines")
    page.get_by_role("button", name="Create", exact=True).click()
    _expect_apps(page)


def _expect_apps(page: Page) -> None:
    expect(page).to_have_url(re.compile(r"/app/organisations/\d+/apps$"))
    expect(page.get_by_text("There are no apps here yet")).to_be_visible()
    wait_for_hydration(page)


def _open_members(page: Page) -> None:
    page.get_by_role("navigation", name="Main").get_by_role(
        "link", name="Members"
    ).click()
    expect(page.get_by_role("link", name=re.compile("You"))).to_be_visible()


def _invite(page: Page, address: str) -> str:
    """Invite somebody, from the page of the members. Gives the link."""
    page.get_by_role("link", name="Invite", exact=True).click()
    page.get_by_label("Their email address").fill(address)
    page.get_by_label("Note (optional)").fill("Come and build with us!")
    page.get_by_role("button", name="Create", exact=True).click()
    return page.get_by_label("Link", exact=True).input_value()


def test_somebody_new_signs_up_with_an_invite_and_is_in(
    page: Page, other: Page
) -> None:
    """With their address verified on the way, if the instance does that."""
    sign_up_and_go_on(page, "Heidi")
    _create_organisation(page)
    _open_members(page)
    address = f"ivan-{uuid.uuid4()}@example.com"
    link = _invite(page, address)

    other.goto(link)
    expect(other.get_by_text("Come and build with us!")).to_be_visible()
    expect(other.get_by_label("Email address")).to_have_value(address)
    fill(other, name="Ivan", password=PASSWORD, repeat_password=PASSWORD)
    other.get_by_role("button", name="Sign up").click()
    recovery_token(other)
    go_on(other)
    _expect_apps(other)

    _open_members(other)
    expect(other.get_by_role("link", name=re.compile("Heidi"))).to_be_visible()
    expect(other.get_by_text("Invites")).to_be_hidden()

    other.goto(link)
    expect(other.get_by_text("This invite was used already")).to_be_visible()


def test_somebody_with_an_account_accepts_and_is_removed_again(
    page: Page, other: Page
) -> None:
    """They sign in on the way. Once removed, there is no organisation for them."""
    sign_up_and_go_on(page, "Judy")
    _create_organisation(page)
    address = sign_up_and_go_on(other, "Karl")
    sign_out(other, address)
    _open_members(page)

    other.goto(_invite(page, address))
    wait_for_hydration(other)
    other.get_by_role("link", name="Sign in").click()
    fill(other, email_address=address, password=PASSWORD)
    other.get_by_role("button", name="Sign in").click()
    expect(other.get_by_role("button", name="Accept")).to_be_visible()
    wait_for_hydration(other)
    other.get_by_role("button", name="Accept").click()
    _expect_apps(other)

    page.reload()
    wait_for_hydration(page)
    page.get_by_role("link", name=re.compile("^Karl")).click()
    page.get_by_role("button", name="Remove").click()
    page.get_by_role("dialog").get_by_role("button", name="Remove").click()
    # Not before the removal is done: while it is asked for, the dialog hides
    # what is behind it.
    expect(page).to_have_url(re.compile(r"/members$"))
    expect(page.get_by_role("link", name=re.compile("^Karl"))).to_be_hidden()

    other.reload()
    expect(other.get_by_text("There is no such organisation")).to_be_visible()
