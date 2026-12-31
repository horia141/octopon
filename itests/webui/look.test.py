"""Tests for what every page looks like."""

from typing import Literal

import pytest
from playwright.sync_api import Page, expect

LIGHT = "rgb(241, 239, 235)"
DARK = "rgb(14, 16, 18)"


@pytest.mark.parametrize(
    ("scheme", "ground", "other", "other_ground"),
    [("light", LIGHT, "dark", DARK), ("dark", DARK, "light", LIGHT)],
)
def test_a_page_follows_the_device(
    page: Page,
    scheme: Literal["light", "dark"],
    ground: str,
    other: Literal["light", "dark"],
    other_ground: str,
) -> None:
    """It is drawn as the device is, and changes with it."""
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(error.message))
    page.on(
        "console",
        lambda message: (
            errors.append(message.text) if message.type == "error" else None
        ),
    )

    page.emulate_media(color_scheme=scheme)
    # The second time, the server knows it too.
    for _ in range(2):
        page.goto("/")
        expect(page.locator("html[data-hydrated]")).to_have_css(
            "background-color", ground
        )
        expect(page.locator("body")).to_have_css("background-color", ground)

    page.emulate_media(color_scheme=other)
    expect(page.locator("body")).to_have_css("background-color", other_ground)

    assert errors == []


def test_an_address_with_nothing_says_so(page: Page) -> None:
    """In a page that looks like the others."""
    page.goto("/nowhere")
    expect(page.get_by_role("alert")).to_contain_text(
        "There is nothing at this address."
    )
