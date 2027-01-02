"""Tests for where workers run."""

import inspect
from pathlib import Path

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.keeper.host.host import RunHost, worker_environment


def test_it_can_be_anywhere() -> None:
    """What looks after runs knows only what it has to do."""
    assert RunHost.__abstractmethods__ == {
        *("start", "is_there", "find_all", "stop", "close"),
    }
    assert inspect.isabstract(RunHost)


def test_a_worker_knows_only_its_own_run() -> None:
    """Wherever it is."""
    access = RunBusAccess("run-7", "hush")
    assert worker_environment(EntityId("7"), 3, access, Path("/work")) == {
        "RUN_REF_ID": "7",
        "RUN_EPOCH": "3",
        "RUN_WORK_PATH": "/work",
        "RUN_BUS_USER": "run-7",
        "RUN_BUS_PASSWORD": "hush",
    }
