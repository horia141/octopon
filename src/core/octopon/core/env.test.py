"""Tests for environments."""

from octopon.core.env import Env


def test_all_but_the_local_one_are_live() -> None:
    """Staging is only for trying things, but is on the internet too."""
    assert [env for env in Env if env.is_live] == [Env.STAGING, Env.PRODUCTION]
