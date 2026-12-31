"""Tests for signing up, in and out, and for a forgotten password."""

import os
import uuid

import pytest
from playwright.sync_api import Page, expect

PASSWORD = "a-Strong-password-1"
NEW_PASSWORD = "battery-staple-42"

# What a local instance always sends.
CODE = "424242"
VERIFIES = os.environ["ITEST_EMAIL_VERIFICATION_STRATEGY"] == "verify"


def _fill(page: Page, **values: str) -> None:
    """Fill in a form, by what its fields are called."""
    # Before the page is alive in the browser, what is typed can get lost.
    expect(page.locator("html[data-hydrated]")).to_be_visible()
    for name, value in values.items():
        label = name.replace("_", " ").capitalize()
        page.get_by_label(label, exact=True).fill(value)


def _recovery_token(page: Page) -> str:
    """The recovery token that the page shows."""
    expect(page.get_by_text("Your recovery token")).to_be_visible()
    return page.get_by_role("code").inner_text()


def _continue(page: Page) -> None:
    """Go on from the recovery token, for whoever just signed up."""
    page.get_by_role("link", name="Continue").click()
    if VERIFIES:
        _fill(page, code=CODE)
        page.get_by_role("button", name="Verify").click()


def test_somebody_signs_up_and_can_come_back_without_their_password(page: Page) -> None:
    """All the way through, with what the server gave them once."""
    address = f"ada-{uuid.uuid4()}@example.com"

    page.goto("/")
    page.get_by_role("link", name="Sign up").click()
    _fill(
        page,
        email_address=address,
        name="Ada",
        password=PASSWORD,
        repeat_password=PASSWORD,
    )
    page.get_by_role("button", name="Sign up").click()
    token = _recovery_token(page)

    _continue(page)
    expect(page.get_by_text("Signed in")).to_be_visible()
    expect(page.get_by_text(address)).to_be_visible()
    page.get_by_role("button", name="Sign out").click()

    # The wrong password first, and then the right one, with the address as others type it.
    _fill(page, email_address=address, password=NEW_PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    expect(
        page.get_by_text("The email address or the password is wrong")
    ).to_be_visible()
    _fill(page, email_address=address.upper(), password=PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    expect(page.get_by_text(address)).to_be_visible()
    page.get_by_role("button", name="Sign out").click()

    page.get_by_role("link", name="Reset password").click()
    _fill(
        page,
        email_address=address,
        recovery_token=token,
        new_password=NEW_PASSWORD,
        repeat_new_password=NEW_PASSWORD,
    )
    page.get_by_role("button", name="Reset password").click()
    assert _recovery_token(page) != token
    page.get_by_role("link", name="Continue").click()
    expect(page.get_by_text(address)).to_be_visible()


def test_an_address_signs_up_once(page: Page) -> None:
    """The second time, the page says why it did not work."""
    address = f"bob-{uuid.uuid4()}@example.com"

    for _ in range(2):
        page.context.clear_cookies()
        page.goto("/app/lifecycle/init/local/create-user")
        _fill(
            page,
            email_address=address,
            name="Bob",
            password=PASSWORD,
            repeat_password=PASSWORD,
        )
        page.get_by_role("button", name="Sign up").click()
        expect(
            page.get_by_text("Your recovery token").or_(page.get_by_role("alert").first)
        ).to_be_visible()

    expect(
        page.get_by_text("Somebody has an account with this email address already")
    ).to_be_visible()


@pytest.mark.skipif(not VERIFIES, reason="The instance does not verify addresses")
def test_a_new_user_gets_nowhere_without_the_code(page: Page) -> None:
    """Not by going around the page, and not with a wrong one."""
    page.goto("/app/lifecycle/init/local/create-user")
    _fill(
        page,
        email_address=f"carol-{uuid.uuid4()}@example.com",
        name="Carol",
        password=PASSWORD,
        repeat_password=PASSWORD,
    )
    page.get_by_role("button", name="Sign up").click()
    _recovery_token(page)

    page.goto("/app")
    expect(page.get_by_text("Verify your email address")).to_be_visible()
    _fill(page, code="000000")
    page.get_by_role("button", name="Verify").click()
    expect(page.get_by_text("The code is wrong.")).to_be_visible()

    page.get_by_role("button", name="Send a new code").click()
    expect(page.get_by_text("A new code is on its way.")).to_be_visible()
    _fill(page, code=CODE)
    page.get_by_role("button", name="Verify").click()
    expect(page.get_by_text("Signed in")).to_be_visible()
