"""The steps that several tests take: signing up and out, and filling in a form."""

import os
import uuid

from playwright.sync_api import Page, expect

PASSWORD = "a-Strong-password-1"  # nosec B105

# What a local instance always sends.
CODE = "424242"
VERIFIES = os.environ["ITEST_EMAIL_VERIFICATION_STRATEGY"] == "verify"


def wait_for_hydration(page: Page) -> None:
    """Until the page is alive in the browser: what is typed or clicked before can get lost."""
    expect(page.locator("html[data-hydrated]")).to_be_visible()


def fill(page: Page, **values: str) -> None:
    """Fill in a form, by what its fields are called."""
    wait_for_hydration(page)
    for name, value in values.items():
        label = name.replace("_", " ").capitalize()
        page.get_by_label(label, exact=True).fill(value)


def recovery_token(page: Page) -> str:
    """The recovery token that the page shows."""
    expect(page.get_by_text("Your recovery token")).to_be_visible()
    return page.get_by_role("code").inner_text()


def go_on(page: Page) -> None:
    """Go on from the recovery token, for whoever just signed up."""
    page.get_by_role("link", name="Continue").click()
    if VERIFIES:
        fill(page, code=CODE)
        page.get_by_role("button", name="Verify").click()


def expect_signed_in(page: Page, address: str) -> None:
    """The menu says who it is."""
    account = page.get_by_role("button", name="Account")
    # Signing in loads another page, and the one before was alive already.
    expect(account).to_be_visible()
    wait_for_hydration(page)
    account.click()
    expect(page.get_by_role("menu").get_by_text(address)).to_be_visible()


def sign_out(page: Page, address: str) -> None:
    """From the menu, once it says that it is them."""
    expect_signed_in(page, address)
    page.get_by_role("menuitem", name="Sign out").click()


def sign_up(page: Page, name: str, address: str | None = None) -> str:
    """Sign up as somebody new, up to their recovery token. Gives their address."""
    address = address or f"{name.lower()}-{uuid.uuid4()}@example.com"
    page.goto("/app/lifecycle/init/local/create-user")
    fill(
        page,
        email_address=address,
        name=name,
        password=PASSWORD,
        repeat_password=PASSWORD,
    )
    page.get_by_role("button", name="Sign up").click()
    return address


def sign_up_and_go_on(page: Page, name: str) -> str:
    """Sign up as somebody new, up to the page that they start on. Gives their address."""
    address = sign_up(page, name)
    recovery_token(page)
    go_on(page)
    expect(page.get_by_text("you are not in one yet")).to_be_visible()
    wait_for_hydration(page)
    return address
