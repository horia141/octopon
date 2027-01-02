"""Tests for the version of a template."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.template.version import AppTemplateVersion
from octopon.core.testing.codecs import stored_and_read_back


def test_it_has_three_numbers() -> None:
    """An app remembers it."""
    version = AppTemplateVersion("1.20.3")

    assert str(version) == "1.20.3"
    assert stored_and_read_back(version) == version


@pytest.mark.parametrize("raw", ["", "1", "1.2", "1.2.3.4", "v1.2.3", "1.2.3-beta"])
def test_it_is_nothing_else(raw: str) -> None:
    """So that one can be compared with another."""
    with pytest.raises(InputValidationError):
        AppTemplateVersion(raw)
