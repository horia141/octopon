"""Passes on what two sides say to each other."""

import asyncio
import contextlib
from pathlib import Path
from typing import Final

_MOST_AT_ONCE: Final[int] = 64 * 1024


async def relay(
    one: tuple[asyncio.StreamReader, asyncio.StreamWriter],
    other: tuple[asyncio.StreamReader, asyncio.StreamWriter],
) -> None:
    """Pass on what each side says to the other, until both are done or one is gone."""
    try:
        async with asyncio.TaskGroup() as both:
            both.create_task(_pass_on(one[0], other[1]))
            both.create_task(_pass_on(other[0], one[1]))
    except* OSError:
        # One side is gone, so the other has nobody to talk to.
        pass
    finally:
        one[1].close()
        other[1].close()


async def serve_socket_on_port(path: Path, port: int) -> asyncio.Server:
    """Have a port of this machine lead to a socket, for programs that know only ports."""

    async def let_in(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            outside = await asyncio.open_unix_connection(path)
        except OSError:
            writer.close()
            return
        await relay((reader, writer), outside)

    return await asyncio.start_server(let_in, "127.0.0.1", port)


async def _pass_on(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    while some := await reader.read(_MOST_AT_ONCE):
        writer.write(some)
        await writer.drain()
    # This side is done, and the other can still have something to say.
    with contextlib.suppress(OSError):
        writer.write_eof()
