"""What runs next to an agent, and has it work."""

# Wiring: builds the worker of a run from its environment, and has it work.

import asyncio
import logging
from typing import Final

import octopon.core
from jupiter.framework import run as framework_run
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.run.agent_use_case import find_agent_use_cases
from jupiter.framework.run.bus.impl.redis import RedisRunBus
from jupiter.framework.run.outside.relay import serve_socket_on_port
from jupiter.framework.run.runner.runner import RunRunner
from jupiter.framework.telemetry.local.local import LocalTelemetry
from jupiter.framework.time_provider import TimeProvider
from octopon.agent_worker.config import build_agent_worker_properties
from redis.asyncio import Redis

LOGGER = logging.getLogger(__name__)

# The image has it in HTTPS_PROXY.
OUTSIDE_PORT: Final[int] = 3128


async def main() -> None:
    """Work until there is nothing more to do in the run."""
    service_properties = build_agent_worker_properties()

    realm_codec_registry = ModuleExplorerRealmCodecRegistry.build_from_module_root(
        octopon.core, framework_run
    )

    # Only now, as what that imports has much to say of itself.
    telemetry = LocalTelemetry()
    telemetry.prepare()

    if service_properties.outside_socket is not None:
        # Every program knows how to use a proxy on a port, and few know one on a socket.
        await serve_socket_on_port(service_properties.outside_socket, OUTSIDE_PORT)

    redis = Redis.from_url(
        service_properties.redis_url,
        username=service_properties.access.user,
        password=service_properties.access.password,
    )
    runner = RunRunner(
        RedisRunBus(realm_codec_registry, redis),
        service_properties.agent,
        find_agent_use_cases(octopon.core),
        realm_codec_registry,
        TimeProvider(),
        run_ref_id=service_properties.run_ref_id,
        epoch=service_properties.epoch,
        folder=service_properties.folder,
    )

    LOGGER.info(
        "Worker %s of run %s starts, with %s",
        service_properties.epoch,
        service_properties.run_ref_id,
        service_properties.agent.__class__.__name__,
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
