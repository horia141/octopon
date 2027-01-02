"""A proxy that leads to a few places, and nowhere else."""

import asyncio
import logging
import re
from collections.abc import Awaitable, Callable, Collection
from pathlib import Path
from typing import Final

from jupiter.framework.run.outside.relay import relay

LOGGER = logging.getLogger(__name__)

# The only port that it leads to, as everything else is not encrypted, or no website.
_HTTPS_PORT: Final[int] = 443
# How long somebody has to say where to, and how long it takes to get there.
_MOST_SECONDS: Final[float] = 15
_REQUEST: Final[re.Pattern[str]] = re.compile(r"CONNECT ([^\s:]+):(\d+) HTTP/1\.[01]")

Connect = Callable[
    [str, int], Awaitable[tuple[asyncio.StreamReader, asyncio.StreamWriter]]
]


class ListedPlacesProxy:
    """A proxy that leads to a few places, and nowhere else.

    It is an HTTP proxy that only knows CONNECT. So it sees where somebody goes, and not
    what they say there.
    """

    _places: Final[frozenset[str]]
    _connect: Final[Connect]

    def __init__(
        self, places: Collection[str], connect: Connect = asyncio.open_connection
    ) -> None:
        """Constructor."""
        self._places = frozenset(place.lower() for place in places)
        self._connect = connect

    async def serve(self, path: Path) -> asyncio.Server:
        """Be there on a socket, for whoever can see that."""
        # One that stopped can have left it.
        path.unlink(missing_ok=True)
        server = await asyncio.start_unix_server(self._let_in, path)
        path.chmod(0o777)
        return server

    async def _let_in(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        """Take somebody to where they want, if that is on the list."""
        try:
            async with asyncio.timeout(_MOST_SECONDS):
                head = (await reader.readuntil(b"\r\n\r\n")).decode("latin-1")
            request = _REQUEST.fullmatch(head.split("\r\n", 1)[0])
            if request is None:
                await _refuse(writer, 405, "Only https gets out of here")
                return
            host, port = request[1].lower(), int(request[2])
            if host not in self._places or port != _HTTPS_PORT:
                LOGGER.info("Somebody wanted to get to %r", f"{host}:{port}")
                await _refuse(
                    writer, 403, f"{host}:{port} is not a place to get to from here"
                )
                return
            try:
                async with asyncio.timeout(_MOST_SECONDS):
                    there = await self._connect(host, port)
            except OSError:
                # That includes that it took too long.
                LOGGER.warning("Could not get to %s", host)
                await _refuse(writer, 502, f"Could not get to {host}")
                return
            writer.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
            await relay((reader, writer), there)
        except (OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
            # They left, or never said where to.
            pass
        finally:
            writer.close()


async def _refuse(writer: asyncio.StreamWriter, status: int, why: str) -> None:
    body = f"{why}\n".encode()
    writer.write(
        f"HTTP/1.1 {status} {why}\r\nContent-Type: text/plain\r\n"
        f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode() + body
    )
    await writer.drain()
