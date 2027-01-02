"""How what runs next to an agent is set up."""

import os
from dataclasses import dataclass
from pathlib import Path

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.agent import Agent
from jupiter.framework.run.agent.impl.claude import ClaudeAgent
from jupiter.framework.run.agent.impl.pretend import PretendAgent
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.keeper.host.host import (
    RUN_BUS_PASSWORD_ENV,
    RUN_BUS_USER_ENV,
    RUN_EPOCH_ENV,
    RUN_FOLDER_ENV,
    RUN_REF_ID_ENV,
)
from jupiter.framework.service_properties import ServiceProperties
from octopon.core.backend_blend import OctoponAgentBackend


@dataclass(frozen=True)
class OctoponAgentWorkerProperties(ServiceProperties):
    """Properties of what runs next to an agent."""

    run_ref_id: EntityId
    # Which worker of the run it is.
    epoch: int
    # The folder that the agent works in.
    folder: Path
    # Where Redis is, and what this is let in with.
    redis_url: str
    access: RunBusAccess
    # What works in it.
    agent: Agent
    # The socket of the proxy that leads outside, if there is no other way.
    outside_socket: Path | None


def build_agent_worker_properties() -> OctoponAgentWorkerProperties:
    """Build the properties from the environment.

    Most are about the one run that it is for. So they come from who starts it, and there is no
    file with others.
    """
    outside_socket = os.getenv("OUTSIDE_SOCKET")
    return OctoponAgentWorkerProperties(
        run_ref_id=EntityId(os.environ[RUN_REF_ID_ENV]),
        epoch=int(os.environ[RUN_EPOCH_ENV]),
        folder=Path(os.environ[RUN_FOLDER_ENV]),
        redis_url=os.environ["REDIS_URL"],
        access=RunBusAccess(
            os.environ[RUN_BUS_USER_ENV], os.environ[RUN_BUS_PASSWORD_ENV]
        ),
        agent=_build_agent(),
        outside_socket=Path(outside_socket) if outside_socket else None,
    )


def _build_agent() -> Agent:
    """Build what works in the run."""
    match OctoponAgentBackend(os.environ["AGENT"]):
        case OctoponAgentBackend.PRETEND:
            return PretendAgent()
        case OctoponAgentBackend.CLAUDE:
            return ClaudeAgent(
                os.environ["AGENT_MODEL"], os.environ["ANTHROPIC_API_KEY"]
            )
        case other:
            raise Exception(f"There is no worker for the agent {other.value}")
