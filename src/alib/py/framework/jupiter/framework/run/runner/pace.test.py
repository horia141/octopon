"""Tests for how fast a worker does what it does by the clock."""

from jupiter.framework.run.runner.pace import RunPace


def test_a_worker_gives_signs_of_life_for_longer_than_it_is_missed() -> None:
    """It says that it is there many times before it would leave by itself."""
    pace = RunPace()

    assert pace.between_batches < pace.before_retry < pace.between_signs
    assert pace.between_signs < pace.until_saved < pace.idle
