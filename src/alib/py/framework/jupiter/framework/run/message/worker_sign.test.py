"""Tests for the signs of life of a worker."""

from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.testing.sample_run_world import there_and_back


def test_it_says_whether_the_worker_stays() -> None:
    """Also after it was carried."""
    assert there_and_back(RunWorkerSign(leaving=True)).leaving
    assert not there_and_back(RunWorkerSign(leaving=False)).leaving
