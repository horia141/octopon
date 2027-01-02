"""How what runs next to an agent is set up."""

import os
from dataclasses import dataclass
from pathlib import Path

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.keeper.host.host import (
    RUN_BUS_PASSWORD_ENV,
    RUN_BUS_USER_ENV,
    RUN_EPOCH_ENV,
    RUN_FOLDER_ENV,
    RUN_REF_ID_ENV,
)
from jupiter.framework.service_properties import ServiceProperties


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
        outside_socket=Path(outside_socket) if outside_socket else None,
    )
