"""Tests for how what runs next to an agent is set up."""

from dataclasses import replace
from pathlib import Path

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.access import RunBusAccess
from octopon.agent_worker.config import (
    OctoponAgentWorkerProperties,
    build_agent_worker_properties,
)


def test_it_is_for_the_run_that_it_was_started_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Who starts it says which one that is."""
    monkeypatch.setenv("RUN_REF_ID", "12")
    monkeypatch.setenv("RUN_EPOCH", "3")
    monkeypatch.setenv("RUN_WORK_PATH", "/work")
    monkeypatch.setenv("RUN_BUS_USER", "run-12")
    monkeypatch.setenv("RUN_BUS_PASSWORD", "hush")
    monkeypatch.setenv("REDIS_URL", "redis://127.0.0.1:8106")
    monkeypatch.delenv("OUTSIDE_SOCKET", raising=False)
    properties = build_agent_worker_properties()
    assert properties == OctoponAgentWorkerProperties(
        run_ref_id=EntityId("12"),
        epoch=3,
        folder=Path("/work"),
        redis_url="redis://127.0.0.1:8106",
        access=RunBusAccess("run-12", "hush"),
        outside_socket=None,
    )

    # As in its image.
    monkeypatch.setenv("OUTSIDE_SOCKET", "/sockets/outside.sock")
    assert build_agent_worker_properties() == replace(
        properties, outside_socket=Path("/sockets/outside.sock")
    )


def test_it_does_not_start_without_one(monkeypatch: pytest.MonkeyPatch) -> None:
    """As there is nothing that it could do."""
    monkeypatch.delenv("RUN_REF_ID", raising=False)
    with pytest.raises(KeyError, match="RUN_REF_ID"):
        build_agent_worker_properties()
