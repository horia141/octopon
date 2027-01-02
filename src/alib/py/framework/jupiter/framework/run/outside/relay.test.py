"""Tests for what passes on what two sides say to each other."""

import asyncio
import socket
from pathlib import Path

import pytest
from jupiter.framework.run.outside.relay import serve_socket_on_port


@pytest.fixture()
def path(tmp_path: Path) -> Path:
    """Where the socket is."""
    return tmp_path / "outside.sock"


async def port_of(server: asyncio.Server) -> int:
    """The port that a server got."""
    port: int = server.sockets[0].getsockname()[1]
    return port


async def test_a_port_leads_to_a_socket(path: Path) -> None:
    """Each side gets all that the other says, also once it has no more to say itself."""

    async def answer(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        said = await reader.read()
        writer.write(said.upper())
        writer.close()

    async with (
        await asyncio.start_unix_server(answer, path),
        await serve_socket_on_port(path, 0) as server,
    ):
        reader, writer = await asyncio.open_connection(
            "127.0.0.1", await port_of(server)
        )
        writer.write(b"hello " * 50_000)
        writer.write_eof()
        async with asyncio.timeout(5):
            assert await reader.read() == b"HELLO " * 50_000
        writer.close()


async def test_it_ends_when_one_side_is_gone(path: Path) -> None:
    """The other is not left waiting."""

    async def leave(_: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        # Without saying goodbye, as somebody who is killed.
        writer.transport.abort()

    async with (
        await asyncio.start_unix_server(leave, path),
        await serve_socket_on_port(path, 0) as server,
    ):
        reader, writer = await asyncio.open_connection(
            "127.0.0.1", await port_of(server)
        )
        async with asyncio.timeout(5):
            assert await reader.read() == b""
        writer.close()


async def test_one_who_leaves_in_the_middle_takes_the_other_along(path: Path) -> None:
    """What it said before does not matter."""
    gone = asyncio.Event()

    async def listen(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            await reader.read()
        finally:
            gone.set()
            writer.close()

    async with (
        await asyncio.start_unix_server(listen, path),
        await serve_socket_on_port(path, 0) as server,
    ):
        _, writer = await asyncio.open_connection("127.0.0.1", await port_of(server))
        writer.write(b"hello")
        await writer.drain()
        # It goes at once, and not with a goodbye.
        sock = writer.get_extra_info("socket")
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b"\x01\0\0\0\0\0\0\0")
        writer.close()
        async with asyncio.timeout(5):
            await gone.wait()


async def test_nobody_is_let_in_while_the_socket_is_not_there(path: Path) -> None:
    """What is at its other end may be starting again."""
    async with await serve_socket_on_port(path, 0) as server:
        reader, writer = await asyncio.open_connection(
            "127.0.0.1", await port_of(server)
        )
        async with asyncio.timeout(5):
            assert await reader.read() == b""
        writer.close()
