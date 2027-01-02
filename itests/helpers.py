"""The steps that several tests take, such as signing up and creating an organisation."""

import os
import re
import uuid

from playwright.sync_api import Page, expect

PASSWORD = "a-Strong-password-1"  # nosec B105

# What a local instance always sends.
CODE = "424242"
VERIFIES = os.environ["ITEST_EMAIL_VERIFICATION_STRATEGY"] == "verify"
HAS_GOOGLE_APPLE = os.environ["ITEST_AUTH_PROVIDER"] == "local-google-apple"
HAS_NOTIFICATIONS = os.environ["ITEST_NOTIFICATIONS"] == "push"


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


def sign_in(page: Page, address: str) -> None:
    """Sign in as somebody who signed up here."""
    page.goto("/app/lifecycle/login/local/login")
    fill(page, email_address=address, password=PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    expect(page.get_by_role("button", name="Account")).to_be_visible()
    wait_for_hydration(page)


def expect_apps(page: Page) -> None:
    """The apps of an organisation, which has none yet."""
    expect(page).to_have_url(re.compile(r"/app/organisations/\d+/apps$"))
    expect(page.get_by_text("There are no apps here yet")).to_be_visible()
    wait_for_hydration(page)


def create_organisation(page: Page, name: str = "Analytical Engines") -> None:
    """Create one, from the page that somebody starts on, up to its apps."""
    page.get_by_role("link", name="Create an organisation").click()
    fill(page, name=name)
    page.get_by_role("button", name="Create", exact=True).click()
    expect_apps(page)


def create_app(page: Page, name: str) -> None:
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


def start_quick_edit(page: Page, wish: str) -> None:
    """Start a quick edit in the app that is open."""
    page.get_by_role("link", name=re.compile("^Quick edits")).click()
    page.wait_for_url("**/quick-edits")
    page.locator("#leaf-panel").get_by_role("link", name="New").click()
    page.get_by_label("What should change?").fill(wish)
    page.get_by_role("button", name="Start").click()
    expect(page).to_have_url(re.compile(r"/quick-edits/\d+$"))


def open_organisation(page: Page) -> None:
    """From the menu of the account. It opens on what is general about it."""
    page.get_by_role("button", name="Account").click()
    page.get_by_role("menuitem", name="Organisation").click()
    expect(page.get_by_label("Created")).to_be_visible()


def open_members(page: Page) -> None:
    """Beside what is general about the organisation."""
    open_organisation(page)
    page.get_by_role("link", name="Members").click()
    expect(page.get_by_role("link", name=re.compile("You"))).to_be_visible()


def invite(page: Page, address: str) -> str:
    """Invite somebody, from the page of the members. Gives the link."""
    page.get_by_role("link", name="Invite", exact=True).click()
    page.get_by_label("Their email address").fill(address)
    page.get_by_label("Note (optional)").fill("Come and build with us!")
    page.get_by_role("button", name="Create", exact=True).click()
    return page.get_by_label("Link", exact=True).input_value()


def sign_up_with_invite(page: Page, link: str, name: str) -> None:
    """Sign up on the page of an invite, up to the organisation."""
    page.goto(link)
    fill(page, name=name, password=PASSWORD, repeat_password=PASSWORD)
    page.get_by_role("button", name="Sign up").click()
    recovery_token(page)
    go_on(page)
