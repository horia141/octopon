"""Tests for whether the database works."""

import inspect

from octopon.core.health.database_check import DatabaseCheck


def test_leaves_it_to_each_database() -> None:
    """How to find out is not the same for all."""
    assert inspect.isabstract(DatabaseCheck)
