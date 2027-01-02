"""The proxy next to the workers, which leads to a few places on the internet."""

# Wiring: serves the proxy from its environment, until it is told to stop.

import asyncio
import logging
import os
from pathlib import Path

from jupiter.framework.run.outside.listed_places_proxy import ListedPlacesProxy
from jupiter.framework.telemetry.local.local import LocalTelemetry

LOGGER = logging.getLogger(__name__)


async def main() -> None:
    """Serve it."""
    telemetry = LocalTelemetry()
    telemetry.prepare()

    places = os.environ["AGENT_PLACES"].split()
    server = await ListedPlacesProxy(places).serve(Path(os.environ["OUTSIDE_SOCKET"]))
    LOGGER.info("Workers can get to %s", ", ".join(places) or "nowhere")
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        LOGGER.info("Stopped")
