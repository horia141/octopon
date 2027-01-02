"""How what runs next to an agent is set up."""

import os
from dataclasses import dataclass
from pathlib import Path

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.keeper.host.impl.process import (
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
    redis_url: str


def build_agent_worker_properties() -> OctoponAgentWorkerProperties:
    """Build the properties from the environment.

    All of them are about the one run that it is for. So they come from who starts it, and
    there is no file with others.
    """
    return OctoponAgentWorkerProperties(
        run_ref_id=EntityId(os.environ[RUN_REF_ID_ENV]),
        epoch=int(os.environ[RUN_EPOCH_ENV]),
        folder=Path(os.environ[RUN_FOLDER_ENV]),
        redis_url=os.environ["REDIS_URL"],
    )
