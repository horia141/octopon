"""Tests for what somebody can have a run do."""

from jupiter.framework.run.command_kind import RunCommandKind


def test_each_has_a_name_of_its_own() -> None:
    """They are saved by it."""
    assert RunCommandKind.get_all_values() == ["start", "say", "answer", "stop"]
