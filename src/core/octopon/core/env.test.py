"""Tests for environments."""

from octopon.core.env import Env


def test_all_but_the_local_one_are_live() -> None:
    """Staging is only for trying things, but is on the internet too."""
    assert [env for env in Env if env.is_live] == [Env.STAGING, Env.PRODUCTION]


def test_all_but_production_are_for_development() -> None:
    """Nobody else uses staging."""
    assert [env for env in Env if env.is_development] == [Env.LOCAL, Env.STAGING]


def test_is_known_by_its_name() -> None:
    """As in the config."""
    assert str(Env.LOCAL) == "local"
