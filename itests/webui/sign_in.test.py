"""Tests for signing up, in and out, and for a forgotten password."""

import uuid

import pytest
from playwright.sync_api import Page, expect

from itests.helpers import (
    CODE,
    PASSWORD,
    VERIFIES,
    expect_signed_in,
    fill,
    go_on,
    recovery_token,
    sign_out,
    sign_up,
)

NEW_PASSWORD = "battery-staple-42"


def test_somebody_signs_up_and_can_come_back_without_their_password(page: Page) -> None:
    """All the way through, with what the server gave them once."""
    address = f"ada-{uuid.uuid4()}@example.com"

    page.goto("/")
    page.get_by_role("link", name="Sign up").click()
    fill(
        page,
        email_address=address,
        name="Ada",
        password=PASSWORD,
        repeat_password=PASSWORD,
    )
    page.get_by_role("button", name="Sign up").click()
    token = recovery_token(page)

    go_on(page)
    expect(page.get_by_text("you are not in one yet")).to_be_visible()
    sign_out(page, address)

    # The wrong password first, and then the right one, with the address as others type it.
    fill(page, email_address=address, password=NEW_PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    expect(
        page.get_by_text("The email address or the password is wrong")
    ).to_be_visible()
    fill(page, email_address=address.upper(), password=PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    sign_out(page, address)

    page.get_by_role("link", name="Reset password").click()
    fill(
        page,
        email_address=address,
        recovery_token=token,
        new_password=NEW_PASSWORD,
        repeat_new_password=NEW_PASSWORD,
    )
    page.get_by_role("button", name="Reset password").click()
    assert recovery_token(page) != token
    page.get_by_role("link", name="Continue").click()
    expect_signed_in(page, address)


def test_an_address_signs_up_once(page: Page) -> None:
    """The second time, the page says why it did not work."""
    address = f"bob-{uuid.uuid4()}@example.com"

    for _ in range(2):
        page.context.clear_cookies()
        sign_up(page, "Bob", address)
        expect(
            page.get_by_text("Your recovery token").or_(page.get_by_role("alert").first)
        ).to_be_visible()

    expect(
        page.get_by_text("Somebody has an account with this email address already")
    ).to_be_visible()


@pytest.mark.skipif(not VERIFIES, reason="The instance does not verify addresses")
def test_a_new_user_gets_nowhere_without_the_code(page: Page) -> None:
    """Not by going around the page, and not with a wrong one."""
    sign_up(page, "Carol")
    recovery_token(page)

    page.goto("/app")
    expect(page.get_by_text("Verify your email address")).to_be_visible()
    fill(page, code="000000")
    page.get_by_role("button", name="Verify").click()
    expect(page.get_by_text("The code is wrong.")).to_be_visible()

    page.get_by_role("button", name="Send a new code").click()
    expect(page.get_by_text("A new code is on its way.")).to_be_visible()
    fill(page, code=CODE)
    page.get_by_role("button", name="Verify").click()
    expect(page.get_by_text("you are not in one yet")).to_be_visible()
