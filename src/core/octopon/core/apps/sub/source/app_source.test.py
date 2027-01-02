"""Tests for what everything that keeps the source of apps is."""

import pytest
from octopon.core.apps.sub.source.app_source import AppSource


def test_it_has_to_say_how_it_keeps_it() -> None:
    """There is none that keeps nothing by accident."""
    with pytest.raises(TypeError, match="create"):
        AppSource()  # type: ignore[abstract]
