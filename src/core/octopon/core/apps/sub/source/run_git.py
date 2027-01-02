"""Running git."""

import asyncio
import contextlib
import os
from collections.abc import Mapping
from typing import Final

# No call should take more than a moment, and one that waits for something waits forever.
_TIMEOUT_SECONDS: Final[float] = 60


async def run_git(
    *args: str,
    stdin: bytes | None = None,
    at_most: int | None = None,
    more_env: Mapping[str, str] | None = None,
) -> bytes:
    """Run git, and give back what it says, or one byte more than `at_most` if it is more."""
    process = await asyncio.create_subprocess_exec(
        "git",
        *(arg.encode() for arg in args),
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        # None of the settings of whoever runs us, and nothing that they have in their
        # environment for git.
        env={
            "PATH": os.environ.get("PATH", os.defpath),
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            **(more_env or {}),
        },
    )
    assert process.stdin
    assert process.stdout
    assert process.stderr
    is_cut = False
    try:
        async with asyncio.timeout(_TIMEOUT_SECONDS):
            errors = asyncio.ensure_future(process.stderr.read())
            # It reads all of it before it says much, so this cannot get stuck.
            with contextlib.suppress(BrokenPipeError, ConnectionResetError):
                process.stdin.write(stdin or b"")
                await process.stdin.drain()
            process.stdin.close()
            said = bytearray()
            while not is_cut and (more := await process.stdout.read(2**16)):
                said += more
                is_cut = at_most is not None and len(said) > at_most
            if is_cut:
                process.kill()
            await process.wait()
            wrong = await errors
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
    if process.returncode != 0 and not is_cut:
        raise Exception(f"git failed: {wrong.decode(errors='replace').strip()}")
    # It comes in pieces of any size, so there can be more than that already.
    return bytes(said if at_most is None else said[: at_most + 1])
