"""Tests for how fast what looks after runs does things by the clock."""

from jupiter.framework.run.keeper.pace import RunKeeperPace


def test_others_do_not_take_over_what_is_only_slow() -> None:
    """It has a run for much longer than any one thing that it does takes."""
    pace = RunKeeperPace()

    assert pace.lease / 3 > pace.between_checks + pace.until_saved
