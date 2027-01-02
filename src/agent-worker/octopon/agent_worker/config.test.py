"""Tests for how what runs next to an agent is set up."""

from dataclasses import replace
from pathlib import Path

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.agent import Agent
from jupiter.framework.run.agent.impl.claude import ClaudeAgent
from jupiter.framework.run.agent.impl.pretend import PretendAgent
from jupiter.framework.run.bus.access import RunBusAccess
from octopon.agent_worker.config import (
    OctoponAgentWorkerProperties,
    build_agent_worker_properties,
)


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """What the program that starts it says."""
    monkeypatch.setenv("RUN_REF_ID", "12")
    monkeypatch.setenv("RUN_EPOCH", "3")
    monkeypatch.setenv("RUN_WORK_PATH", "/work")
    monkeypatch.setenv("RUN_BUS_USER", "run-12")
    monkeypatch.setenv("RUN_BUS_PASSWORD", "hush")
    monkeypatch.setenv("REDIS_URL", "redis://127.0.0.1:8106")
    monkeypatch.setenv("AGENT", "pretend")
    monkeypatch.delenv("OUTSIDE_SOCKET", raising=False)


def test_it_is_for_the_run_that_it_was_started_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Who starts it says which one that is."""
    properties = build_agent_worker_properties()
    assert properties == OctoponAgentWorkerProperties(
        run_ref_id=EntityId("12"),
        epoch=3,
        folder=Path("/work"),
        redis_url="redis://127.0.0.1:8106",
        access=RunBusAccess("run-12", "hush"),
        agent=properties.agent,
        outside_socket=None,
    )

    # As in its image.
    monkeypatch.setenv("OUTSIDE_SOCKET", "/sockets/outside.sock")
    with_socket = build_agent_worker_properties()
    assert with_socket == replace(
        properties,
        agent=with_socket.agent,
        outside_socket=Path("/sockets/outside.sock"),
    )


@pytest.mark.parametrize(
    ("name", "the_type"), [("pretend", PretendAgent), ("claude", ClaudeAgent)]
)
def test_it_has_the_agent_of_the_instance(
    monkeypatch: pytest.MonkeyPatch, name: str, the_type: type[Agent]
) -> None:
    """Only one of them needs more."""
    monkeypatch.setenv("AGENT", name)
    monkeypatch.setenv("AGENT_MODEL", "sonnet")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "a-key")

    assert isinstance(build_agent_worker_properties().agent, the_type)


def test_it_does_not_start_without_an_agent(monkeypatch: pytest.MonkeyPatch) -> None:
    """Nobody starts it then either."""
    monkeypatch.setenv("AGENT", "noop")
    with pytest.raises(Exception, match="no worker for the agent noop"):
        build_agent_worker_properties()


def test_it_does_not_start_without_a_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """As there is nothing that it could do."""
    monkeypatch.delenv("RUN_REF_ID")
    with pytest.raises(KeyError, match="RUN_REF_ID"):
        build_agent_worker_properties()
