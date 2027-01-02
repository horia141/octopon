"""What runs next to an agent, and has it work."""

# Wiring: builds the worker of a run from its environment, and has it work.

import asyncio
import logging

import octopon.core
from jupiter.framework import run as framework_run
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.run.agent.impl.pretend import PretendAgent
from jupiter.framework.run.agent_use_case import find_agent_use_cases
from jupiter.framework.run.bus.impl.redis import RedisRunBus
from jupiter.framework.run.runner.runner import RunRunner
from jupiter.framework.telemetry.local.local import LocalTelemetry
from jupiter.framework.time_provider import TimeProvider
from octopon.agent_worker.config import build_agent_worker_properties
from redis.asyncio import Redis

LOGGER = logging.getLogger(__name__)


async def main() -> None:
    """Work until there is nothing more to do in the run."""
    service_properties = build_agent_worker_properties()

    realm_codec_registry = ModuleExplorerRealmCodecRegistry.build_from_module_root(
        octopon.core, framework_run
    )

    # Only now, as what that imports has much to say of itself.
    telemetry = LocalTelemetry()
    telemetry.prepare()

    redis = Redis.from_url(service_properties.redis_url)
    runner = RunRunner(
        RedisRunBus(realm_codec_registry, redis),
        PretendAgent(),
        find_agent_use_cases(octopon.core),
        realm_codec_registry,
        TimeProvider(),
        run_ref_id=service_properties.run_ref_id,
        epoch=service_properties.epoch,
        folder=service_properties.folder,
    )

    LOGGER.info(
        "Worker %s of run %s starts",
        service_properties.epoch,
        service_properties.run_ref_id,
    )
    try:
        await runner.work()
    finally:
        await redis.aclose()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        LOGGER.info("Stopped")
