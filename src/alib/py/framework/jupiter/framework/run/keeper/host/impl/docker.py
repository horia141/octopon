"""Workers that are Docker containers."""

import asyncio
import contextlib
import os
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.keeper.host.host import RunHost, worker_environment

# What the image has: its user, which is not root, and where the agent works.
_USER: Final[str] = "1000:1000"
WORK_PATH: Final[Path] = Path("/work")
# Where the sockets are in a container.
SOCKETS_PATH: Final[Path] = Path("/sockets")
# How Docker says that there is no such container, and that it is almost so.
_NO_SUCH: Final[str] = "No such container"
_ALMOST_GONE: Final[str] = "is already in progress"


class DockerError(Exception):
    """Error raised when Docker does not do what it is asked to."""


@dataclass(frozen=True)
class DockerLimits:
    """What a worker can use, with everything that its agent starts."""

    memory: str = "4g"
    processors: float = 2
    processes: int = 1024
    # However long a run takes, another worker can go on with it.
    hours: int = 12


class DockerRunHost(RunHost):
    """Workers that are Docker containers.

    A worker has no network at all, no folder of the machine, and is not root. All that it can
    get to are the sockets in a volume: that of what carries messages, and that of a proxy
    which leads to a few places outside. So it is the same on every machine, whatever can be
    reached from a container there.

    They go on when this program stops, and are found again by their names.
    """

    _image: Final[str]
    _command: Final[Sequence[str]]
    _environment: Final[Mapping[str, str]]
    _sockets_volume: Final[str]
    _name_prefix: Final[str]
    _limits: Final[DockerLimits]
    _docker: Final[Sequence[str]]
    # What repeats here what each container says, until it ends.
    _listeners: Final[dict[str, asyncio.subprocess.Process]]

    def __init__(
        self,
        image: str,
        command: Sequence[str],
        environment: Mapping[str, str],
        *,
        sockets_volume: str,
        name_prefix: str,
        limits: DockerLimits | None = None,
        docker: Sequence[str] = ("docker",),
    ) -> None:
        """Constructor.

        A worker gets this environment, and nothing of that of this program. The names of
        their containers all start with the prefix.
        """
        self._image = image
        self._command = command
        self._environment = environment
        self._sockets_volume = sockets_volume
        self._name_prefix = name_prefix
        self._limits = limits or DockerLimits()
        self._docker = docker
        self._listeners = {}

    async def start(
        self, run_ref_id: EntityId, epoch: int, access: RunBusAccess
    ) -> None:
        """Start a worker for a run, in a container of its own that is deleted after it."""
        name = self._name(run_ref_id, epoch)
        environment = {
            **self._environment,
            **worker_environment(run_ref_id, epoch, access, WORK_PATH),
        }
        await self._ask_docker(
            *("run", "--detach", "--rm", "--init", f"--name={name}"),
            *("--network=none", f"--user={_USER}", "--cap-drop=ALL"),
            "--security-opt=no-new-privileges",
            f"--memory={self._limits.memory}",
            # The same, which means that there is no swap on top of it.
            f"--memory-swap={self._limits.memory}",
            f"--cpus={self._limits.processors}",
            f"--pids-limit={self._limits.processes}",
            f"--volume={self._sockets_volume}:{SOCKETS_PATH}:ro",
            # Only the names, as others on this machine can see what programs are started with.
            *(f"--env={key}" for key in environment),
            self._image,
            *("timeout", "--kill-after=30s", f"{self._limits.hours}h"),
            *self._command,
            environment=environment,
        )
        await self._listen(name, "--tail=all")

    async def is_there(self, run_ref_id: EntityId, epoch: int) -> bool:
        """Whether a worker still runs, which another program may have started."""
        name = self._name(run_ref_id, epoch)
        listener = self._listeners.get(name)
        if listener is not None and listener.returncode is None:
            return True
        self._listeners.pop(name, None)
        try:
            running = await self._ask_docker(
                "container", "inspect", "--format={{.State.Running}}", name
            )
        except DockerError as err:
            if _NO_SUCH in str(err):
                return False
            raise
        if running != "true":
            return False
        await self._listen(name, "--tail=0")
        return True

    async def find_all(self) -> list[tuple[EntityId, int]]:
        """All workers that are there, also if they never got to start."""
        names = await self._ask_docker(
            *("ps", "--all", f"--filter=name=^{self._name_prefix}-run-"),
            "--format={{.Names}}",
        )
        pattern = re.compile(rf"{re.escape(self._name_prefix)}-run-(\d+)-(\d+)")
        return [
            (EntityId(found[1]), int(found[2]))
            for name in names.splitlines()
            if (found := pattern.fullmatch(name))
        ]

    async def stop(self, run_ref_id: EntityId, epoch: int) -> None:
        """Stop a worker, whatever it is doing. It can be stuck, so it is not asked to."""
        name = self._name(run_ref_id, epoch)
        try:
            await self._ask_docker("rm", "--force", name)
        except DockerError as err:
            if _NO_SUCH not in str(err) and _ALMOST_GONE not in str(err):
                raise
        if listener := self._listeners.pop(name, None):
            await listener.wait()

    async def close(self) -> None:
        """Leave them, as they go on without this program."""
        listeners = list(self._listeners.values())
        self._listeners.clear()
        for listener in listeners:
            with contextlib.suppress(ProcessLookupError):
                listener.terminate()
            await listener.wait()

    async def _listen(self, name: str, since: str) -> None:
        """Repeat what a container says where this program says things too."""
        self._listeners[name] = await asyncio.create_subprocess_exec(
            *self._docker, "logs", "--follow", since, name
        )

    async def _ask_docker(
        self, *args: str, environment: Mapping[str, str] | None = None
    ) -> str:
        """Have Docker do something, and give what it says."""
        process = await asyncio.create_subprocess_exec(
            *self._docker,
            *args,
            env={**os.environ, **(environment or {})},
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        out, err = await process.communicate()
        if process.returncode != 0:
            raise DockerError(err.decode().strip() or f"Docker could not {args[0]}")
        return out.decode().strip()

    def _name(self, run_ref_id: EntityId, epoch: int) -> str:
        return f"{self._name_prefix}-run-{run_ref_id}-{epoch}"
