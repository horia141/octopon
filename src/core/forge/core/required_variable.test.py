"""Tests for reading what a program cannot do without."""

import pytest
from forge.core.required_variable import required_variable


def test_gives_what_is_set(monkeypatch: pytest.MonkeyPatch) -> None:
    """As it is."""
    monkeypatch.setenv("SOMETHING", " a=b ")
    assert required_variable("SOMETHING") == " a=b "


def test_refuses_what_is_missing_or_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    """And says what that is."""
    monkeypatch.delenv("SOMETHING", raising=False)
    with pytest.raises(ValueError, match="SOMETHING is not set"):
        required_variable("SOMETHING")
    monkeypatch.setenv("SOMETHING", "")
    with pytest.raises(ValueError, match="SOMETHING is not set"):
        required_variable("SOMETHING")
