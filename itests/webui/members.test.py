"""Tests for inviting others to an organisation, and what they can do there."""

import re
import uuid
from collections.abc import Callable

from playwright.sync_api import Page, expect

from itests.helpers import (
    PASSWORD,
    create_organisation,
    expect_apps,
    fill,
    invite,
    open_members,
    sign_out,
    sign_up_and_go_on,
    sign_up_with_invite,
    wait_for_hydration,
)


def test_somebody_new_signs_up_with_an_invite_and_is_in(
    page: Page, somebody_else: Callable[[], Page]
) -> None:
    """With their address verified on the way, if the instance does that."""
    other = somebody_else()
    sign_up_and_go_on(page, "Heidi")
    create_organisation(page)
    open_members(page)
    address = f"ivan-{uuid.uuid4()}@example.com"
    link = invite(page, address)

    other.goto(link)
    expect(other.get_by_text("Come and build with us!")).to_be_visible()
    expect(other.get_by_label("Email address")).to_have_value(address)
    sign_up_with_invite(other, link, "Ivan")
    expect_apps(other)

    open_members(other)
    expect(other.get_by_role("link", name=re.compile("Heidi"))).to_be_visible()
    expect(other.get_by_text("Invites")).to_be_hidden()

    other.goto(link)
    expect(other.get_by_text("This invite was used already")).to_be_visible()


def test_somebody_with_an_account_accepts_and_is_removed_again(
    page: Page, somebody_else: Callable[[], Page]
) -> None:
    """They sign in on the way. Once removed, there is no organisation for them."""
    other = somebody_else()
    sign_up_and_go_on(page, "Judy")
    create_organisation(page)
    address = sign_up_and_go_on(other, "Karl")
    sign_out(other, address)
    open_members(page)

    other.goto(invite(page, address))
    wait_for_hydration(other)
    other.get_by_role("link", name="Sign in").click()
    fill(other, email_address=address, password=PASSWORD)
    other.get_by_role("button", name="Sign in").click()
    expect(other.get_by_role("button", name="Accept")).to_be_visible()
    wait_for_hydration(other)
    other.get_by_role("button", name="Accept").click()
    expect_apps(other)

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
