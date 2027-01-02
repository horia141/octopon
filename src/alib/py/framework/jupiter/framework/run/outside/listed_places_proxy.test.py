"""Tests for the proxy that leads to a few places."""

import asyncio
import stat
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from jupiter.framework.run.outside import listed_places_proxy
from jupiter.framework.run.outside.listed_places_proxy import ListedPlacesProxy


@pytest.fixture()
def path(tmp_path: Path) -> Path:
    """Where the proxy is."""
    return tmp_path / "proxy.sock"


@pytest.fixture()
async def been_to(path: Path) -> AsyncIterator[list[str]]:
    """Where somebody got to through the proxy, which leads to two places."""
    been_to: list[str] = []

    async def echo(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        writer.write(await reader.read())
        writer.close()

    async def connect(
        host: str, port: int
    ) -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
        if host == "down.example.com":
            raise ConnectionRefusedError
        been_to.append(f"{host}:{port}")
        return await asyncio.open_unix_connection(path.with_name("there.sock"))

    proxy = ListedPlacesProxy(["Packages.example.com", "down.example.com"], connect)
    async with (
        await asyncio.start_unix_server(echo, path.with_name("there.sock")),
        await proxy.serve(path),
    ):
        yield been_to


async def ask(path: Path, what: bytes) -> str:
    """Say something to the proxy, and give all that it answers."""
    reader, writer = await asyncio.open_unix_connection(path)
    writer.write(what)
    writer.write_eof()
    async with asyncio.timeout(5):
        answer = await reader.read()
    writer.close()
    return answer.decode()


async def test_it_leads_to_a_place_on_the_list(path: Path, been_to: list[str]) -> None:
    """From there on it only passes on what both say."""
    answer = await ask(
        path,
        b"CONNECT packages.example.com:443 HTTP/1.1\r\nHost: whatever\r\n\r\nhello",
    )
    assert answer == "HTTP/1.1 200 Connection Established\r\n\r\nhello"
    assert been_to == ["packages.example.com:443"]


@pytest.mark.parametrize(
    "where",
    [
        "example.com:443",
        "evil-packages.example.com:443",
        "packages.example.com.evil.com:443",
        "packages.example.com:22",
        "127.0.0.1:443",
    ],
)
async def test_it_leads_nowhere_else(
    path: Path, been_to: list[str], where: str
) -> None:
    """Whoever asks is told so, as they may be able to tell somebody."""
    answer = await ask(path, f"CONNECT {where} HTTP/1.1\r\n\r\n".encode())
    assert answer.startswith("HTTP/1.1 403 ")
    assert answer.endswith(f"\r\n\r\n{where} is not a place to get to from here\n")
    assert been_to == []


@pytest.mark.parametrize(
    "what",
    [
        b"GET http://packages.example.com/ HTTP/1.1\r\n\r\n",
        b"CONNECT [::1]:443 HTTP/1.1\r\n\r\n",
        b"hello\r\n\r\n",
    ],
)
async def test_it_only_knows_https(path: Path, been_to: list[str], what: bytes) -> None:
    """It would see what is said otherwise, and so would others."""
    assert (await ask(path, what)).startswith("HTTP/1.1 405 ")
    assert been_to == []


async def test_it_says_if_a_place_is_not_there(path: Path, been_to: list[str]) -> None:
    """That is not the same as not being allowed to."""
    answer = await ask(path, b"CONNECT down.example.com:443 HTTP/1.1\r\n\r\n")
    assert answer.startswith("HTTP/1.1 502 ")
    assert been_to == []


async def test_it_waits_for_nobody_forever(
    path: Path, been_to: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Neither who says nothing, nor who never stops."""
    assert await ask(path, b"CONNECT ") == ""
    assert await ask(path, b"x" * 100_000) == ""

    monkeypatch.setattr(listed_places_proxy, "_MOST_SECONDS", 0.01)
    reader, writer = await asyncio.open_unix_connection(path)
    async with asyncio.timeout(5):
        assert await reader.read() == b""
    writer.close()
    assert been_to == []


async def test_another_user_can_reach_it(path: Path) -> None:
    """Also where one that stopped was before."""
    path.touch()
    async with await ListedPlacesProxy([]).serve(path):
        assert stat.S_ISSOCK(path.stat().st_mode)
        assert stat.S_IMODE(path.stat().st_mode) == 0o777
