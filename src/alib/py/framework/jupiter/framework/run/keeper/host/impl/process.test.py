"""Tests for workers that are plain processes on this machine."""

import asyncio
import logging
import os
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.keeper.host.impl import process
from jupiter.framework.run.keeper.host.impl.process import ProcessRunHost

RUN = EntityId("7")
ACCESS = RunBusAccess("run-7", "hush")


async def until(such: Callable[[], bool]) -> None:
    """Wait for something to be so."""
    async with asyncio.timeout(10):
        while not such():
            await asyncio.sleep(0.01)


def host(code: str, **environment: str) -> ProcessRunHost:
    """One whose workers run some Python code."""
    return ProcessRunHost([sys.executable, "-c", code], environment)


async def test_a_worker_knows_what_it_is_for_and_nothing_else(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """The keys of this program are none of its business. Its folder goes with it."""
    monkeypatch.setenv("A_SECRET", "hush")
    out = tmp_path / "out"
    workers = host(
        "import os, pathlib\n"
        "env = os.environ\n"
        "folder = pathlib.Path(env['RUN_WORK_PATH'])\n"
        "pathlib.Path(env['OUT']).write_text('|'.join([env['RUN_REF_ID'],"
        "env['RUN_EPOCH'], str(folder.is_dir()), str('A_SECRET' in env), str(folder)]))\n",
        OUT=str(out),
    )

    with caplog.at_level(logging.INFO):
        await workers.start(RUN, 3, ACCESS)
        async with asyncio.timeout(10):
            while await workers.is_there(RUN, 3):
                await asyncio.sleep(0.01)

    *said, folder = out.read_text().split("|")
    assert said == ["7", "3", "True", "False"]
    assert not Path(folder).exists()
    assert "The worker of run 7 ended with 0" in caplog.text


async def test_a_worker_can_be_stopped() -> None:
    """One that is gone already stays so, and there is none of a later number."""
    workers = host("import time; time.sleep(60)")
    await workers.start(RUN, 1, ACCESS)
    assert await workers.is_there(RUN, 1)
    assert not await workers.is_there(RUN, 2)
    assert await workers.find_all() == [(RUN, 1)]

    await workers.stop(RUN, 1)
    await workers.stop(RUN, 1)

    assert not await workers.is_there(RUN, 1)
    assert await workers.find_all() == []


async def test_a_worker_that_does_not_want_to_stop_is_killed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It had its time."""
    monkeypatch.setattr(process, "_STOPS_IN_SECONDS", 0.1)
    ready = tmp_path / "ready"
    workers = host(
        "import os, pathlib, signal, time\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
        "pathlib.Path(os.environ['READY']).touch()\n"
        "time.sleep(60)\n",
        READY=str(ready),
    )
    await workers.start(RUN, 1, ACCESS)
    await until(ready.exists)

    await workers.stop(RUN, 1)

    assert not await workers.is_there(RUN, 1)


async def test_they_all_stop_with_this_program(tmp_path: Path) -> None:
    """Nobody would look after them any more."""
    workers = host(
        "import os, pathlib, time\n"
        "folder = pathlib.Path(os.environ['OUT'])\n"
        "(folder / os.environ['RUN_REF_ID']).write_text(str(os.getpid()))\n"
        "time.sleep(60)\n",
        OUT=str(tmp_path),
    )
    for ref_id in ("1", "2"):
        await workers.start(EntityId(ref_id), 1, ACCESS)
    pid_files = [tmp_path / "1", tmp_path / "2"]
    await until(lambda: all(it.exists() and it.read_text() for it in pid_files))

    await workers.close()

    for pid_file in pid_files:
        with pytest.raises(ProcessLookupError):
            os.kill(int(pid_file.read_text()), 0)
