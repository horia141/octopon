"""Tests for the name of a template."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.testing.codecs import stored_and_read_back


def test_it_is_that_of_a_folder() -> None:
    """An app remembers it."""
    name = AppTemplateName("single-page-app")

    assert str(name) == "single-page-app"
    assert stored_and_read_back(name) == name


@pytest.mark.parametrize("raw", ["", "Empty", "a b", "../secrets", "a--b", "-a"])
def test_it_is_not_just_anything(raw: str) -> None:
    """It comes from whoever makes an app."""
    with pytest.raises(InputValidationError):
        AppTemplateName(raw)
