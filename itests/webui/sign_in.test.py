"""Tests for signing up, in and out, and for a forgotten password."""

import uuid

from playwright.sync_api import Page, expect

PASSWORD = "a-Strong-password-1"
NEW_PASSWORD = "battery-staple-42"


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

    page.get_by_role("link", name="Continue").click()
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
