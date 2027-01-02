"""Tests for how fast what looks after runs does things by the clock."""

from jupiter.framework.run.keeper.pace import RunKeeperPace
from jupiter.framework.run.runner.pace import RunPace


def test_others_do_not_take_over_what_is_only_slow() -> None:
    """It has a run for much longer than any one thing that it does takes."""
    pace = RunKeeperPace()

    assert pace.lease / 3 > pace.between_checks + pace.until_saved


def test_a_worker_that_is_only_slow_is_not_taken_for_gone() -> None:
    """It says something many times before that."""
    assert RunKeeperPace().until_silent > 10 * RunPace().between_signs
