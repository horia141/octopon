"""Tests for signing up, in and out, and for a forgotten password."""

import re
import urllib.parse
import uuid

import pytest
from playwright.sync_api import Page, Route, expect

from itests.helpers import (
    CODE,
    HAS_GOOGLE,
    PASSWORD,
    VERIFIES,
    expect_signed_in,
    fill,
    go_on,
    recovery_token,
    sign_out,
    sign_up,
    wait_for_hydration,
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


@pytest.mark.skipif(not HAS_GOOGLE, reason="The instance does not have Google")
def test_whoever_changes_their_mind_at_google_is_back_at_signing_in(page: Page) -> None:
    """The way there and back is the real one. Only the page of Google is not."""
    asked: list[dict[str, list[str]]] = []

    def say_no(route: Route) -> None:
        # The browser cannot be stopped on its way to Google once it follows this.
        response = route.fetch(max_redirects=0)
        google = urllib.parse.urlparse(response.headers["location"])
        assert google.hostname == "accounts.google.com"
        query = urllib.parse.parse_qs(google.query)
        asked.append(query)
        answer = urllib.parse.urlencode(
            {"error": "access_denied", "state": query["state"][0]}
        )
        location = f"{query['redirect_uri'][0]}?{answer}"
        route.fulfill(
            response=response, headers={**response.headers, "location": location}
        )

    page.route("**/app/lifecycle/init/google/prepare?*", say_no)
    page.goto("/app/lifecycle/init/local/create-user")
    wait_for_hydration(page)
    page.get_by_role("link", name="Google").click()

    expect(page).to_have_url(re.compile("/app/lifecycle/login/local/login$"))
    expect(page.get_by_role("button", name="Sign in")).to_be_visible()
    [query] = asked
    assert query["response_type"] == ["code"]
    assert query["redirect_uri"][0].endswith("/app/lifecycle/init/google/ready")
