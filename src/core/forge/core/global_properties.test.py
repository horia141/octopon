"""Tests for what is the same for every program."""

import pytest
from forge.core.env import Env
from forge.core.testing.global_properties import make_global_properties
from jupiter.framework.value import EnumValue


@pytest.mark.parametrize(
    ("only_for", "excluded", "allowed"),
    [
        (None, None, True),
        ([Env.LOCAL, Env.STAGING], None, True),
        ([Env.PRODUCTION], None, False),
        (None, [Env.PRODUCTION], True),
        (None, [Env.LOCAL], False),
        ([Env.LOCAL], [Env.LOCAL], False),
    ],
)
def test_allows_what_is_for_its_environment(
    only_for: list[EnumValue] | None, excluded: list[EnumValue] | None, allowed: bool
) -> None:
    """And what does not say what it is for."""
    assert make_global_properties().allows(only_for, excluded) == allowed
