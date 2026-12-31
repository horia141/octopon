"""Tests for what the web UI says of whether ThoughtForge works."""

from playwright.sync_api import Page, expect


def test_health_goes_through_to_the_database(page: Page) -> None:
    """The page asks the server, and the server asks the database."""
    page.goto("/")
    expect(page.get_by_role("heading", name="ThoughtForge")).to_be_visible()
    expect(page.get_by_text("The server works")).to_be_visible()
    expect(page.get_by_text("The database works")).to_be_visible()
