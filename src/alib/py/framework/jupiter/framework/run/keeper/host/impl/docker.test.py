"""Tests for workers that are Docker containers. A small program stands in for Docker."""

import asyncio
import json
import sys
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.keeper.host.impl.docker import (
    DockerError,
    DockerLimits,
    DockerRunHost,
)

RUN = EntityId("7")
ACCESS = RunBusAccess("run-7", "hush")
NAME = "sample-run-7-3"

# Each container is a file in the folder that it is started in. It writes down what it is asked.
DOCKER = """
import json, os, pathlib, signal, sys, time
folder = pathlib.Path(sys.argv[1])
args = sys.argv[2:]
asked = {"args": args, "env": {k: v for k, v in os.environ.items() if k.startswith("RUN_")}}
with (folder / "asked").open("a") as out:
    out.write(json.dumps(asked) + "\\n")
if (folder / "broken").exists():
    sys.exit("Cannot connect to the Docker daemon")
if args[0] == "run":
    name = next(a for a in args if a.startswith("--name=")).removeprefix("--name=")
    (folder / name).write_text("true")
    sys.exit()
if args[0] == "ps":
    print("\\n".join(it.name for it in folder.iterdir() if it.name.startswith("sample")))
    sys.exit()
container = folder / args[-1]
if not container.exists():
    sys.exit(f"Error response from daemon: No such container: {args[-1]}")
if args[0] == "container":
    print(container.read_text())
elif args[0] == "rm":
    stuck = container.read_text() == "stuck"
    container.unlink()
    if stuck:
        sys.exit(f"Error: removal of container {args[-1]} is already in progress")
elif args[0] == "logs":
    print("It says something", flush=True)
    while container.exists() and container.read_text() == "true":
        time.sleep(0.01)
"""


class SampleDocker:
    """What stands in for Docker."""

    def __init__(self, folder: Path) -> None:
        """Constructor."""
        self.folder = folder
        self.hosts: list[DockerRunHost] = []
        (folder / "docker.py").write_text(DOCKER)

    def host(self, limits: DockerLimits | None = None) -> DockerRunHost:
        """A host that uses it."""
        host = DockerRunHost(
            "sample-image",
            ["python", "-m", "sample"],
            {"SAYS": "hello"},
            sockets_volume="sample-sockets",
            name_prefix="sample",
            limits=limits,
            docker=[sys.executable, str(self.folder / "docker.py"), str(self.folder)],
        )
        self.hosts.append(host)
        return host

    def asked(self, for_what: str) -> list[dict[str, list[str] | dict[str, str]]]:
        """What it was asked for, with what was in the environment."""
        lines = (self.folder / "asked").read_text().splitlines()
        return [
            asked
            for line in lines
            if (asked := json.loads(line))["args"][0] == for_what
        ]


@pytest.fixture()
async def docker(tmp_path: Path) -> AsyncIterator[SampleDocker]:
    """One with no containers."""
    docker = SampleDocker(tmp_path)
    yield docker
    for host in docker.hosts:
        await host.close()


async def until_gone(host: DockerRunHost) -> None:
    """Wait for the worker not to be there any more."""
    async with asyncio.timeout(10):
        while await host.is_there(RUN, 3):
            await asyncio.sleep(0.01)


async def test_a_worker_can_do_little(docker: SampleDocker) -> None:
    """It gets what it needs, and what it must not have is nowhere that others see."""
    await docker.host(DockerLimits("1g", 0.5, 64, 2)).start(RUN, 3, ACCESS)

    [asked] = docker.asked("run")
    assert asked["args"] == [
        *("run", "--detach", "--rm", "--init", "--name=sample-run-7-3"),
        *("--network=none", "--user=1000:1000", "--cap-drop=ALL"),
        *("--security-opt=no-new-privileges", "--memory=1g", "--memory-swap=1g"),
        *("--cpus=0.5", "--pids-limit=64", "--volume=sample-sockets:/sockets:ro"),
        *("--env=SAYS", "--env=RUN_REF_ID", "--env=RUN_EPOCH", "--env=RUN_WORK_PATH"),
        *("--env=RUN_BUS_USER", "--env=RUN_BUS_PASSWORD", "sample-image"),
        *("timeout", "--kill-after=30s", "2h", "python", "-m", "sample"),
    ]
    assert asked["env"] == {
        "RUN_REF_ID": "7",
        "RUN_EPOCH": "3",
        "RUN_WORK_PATH": "/work",
        "RUN_BUS_USER": "run-7",
        "RUN_BUS_PASSWORD": "hush",
    }


async def test_it_is_there_until_it_ends(docker: SampleDocker) -> None:
    """Docker is not asked each time, as it is heard when one ends."""
    host = docker.host()
    await host.start(RUN, 3, ACCESS)

    assert await host.is_there(RUN, 3)
    assert len(docker.asked("run")) == 1
    assert docker.asked("container") == []
    assert not await host.is_there(RUN, 4)

    (docker.folder / NAME).unlink()
    await until_gone(host)


async def test_one_that_ended_and_is_not_deleted_yet_is_gone(
    docker: SampleDocker,
) -> None:
    """Docker takes a moment for that."""
    host = docker.host()
    await host.start(RUN, 3, ACCESS)
    (docker.folder / NAME).write_text("false")
    await until_gone(host)


async def test_it_goes_on_without_this_program(docker: SampleDocker) -> None:
    """The next one finds it, and hears what it says from then on."""
    first = docker.host()
    await first.start(RUN, 3, ACCESS)
    await first.close()

    second = docker.host()
    assert await second.is_there(RUN, 3)
    assert await second.is_there(RUN, 3)

    assert len(docker.asked("container")) == 1
    from_now_on = ["logs", "--follow", "--tail=0", NAME]
    async with asyncio.timeout(10):
        while from_now_on not in [asked["args"] for asked in docker.asked("logs")]:
            await asyncio.sleep(0.01)


async def test_it_can_be_stopped(docker: SampleDocker) -> None:
    """Also one that is gone already."""
    host = docker.host()
    await host.start(RUN, 3, ACCESS)

    await host.stop(RUN, 3)
    await host.stop(RUN, 3)

    assert not await host.is_there(RUN, 3)
    assert docker.asked("rm")[0]["args"] == ["rm", "--force", NAME]


async def test_one_that_is_about_to_be_gone_is_not_waited_for(
    docker: SampleDocker,
) -> None:
    """Docker deletes it by itself too, and then says that it does already."""
    host = docker.host()
    (docker.folder / NAME).write_text("stuck")

    await host.stop(RUN, 3)

    assert not await host.is_there(RUN, 3)


async def test_all_of_them_can_be_found(docker: SampleDocker) -> None:
    """Of this instance, whoever started them, and nothing that is only called alike."""
    await docker.host().start(RUN, 3, ACCESS)
    await docker.host().start(EntityId("12"), 1, ACCESS)
    for other in ("sample-run-7-3-again", "sample-redis"):
        (docker.folder / other).write_text("true")

    found = await docker.host().find_all()

    assert sorted(found, key=str) == [(EntityId("12"), 1), (RUN, 3)]
    [asked] = docker.asked("ps")
    assert asked["args"] == [
        *("ps", "--all", "--filter=name=^sample-run-", "--format={{.Names}}")
    ]


async def test_closing_does_not_mind_what_ended(docker: SampleDocker) -> None:
    """At the same moment, or just before."""
    host = docker.host()
    await host.start(RUN, 3, ACCESS)
    (docker.folder / NAME).unlink()
    await asyncio.sleep(0.2)
    await host.close()


async def test_not_reaching_docker_is_not_the_same_as_gone(
    docker: SampleDocker,
) -> None:
    """A second worker would be started next to the first."""
    host = docker.host()
    (docker.folder / "broken").touch()

    with pytest.raises(DockerError, match="Cannot connect"):
        await host.start(RUN, 3, ACCESS)
    with pytest.raises(DockerError, match="Cannot connect"):
        await host.is_there(RUN, 3)
    with pytest.raises(DockerError, match="Cannot connect"):
        await host.find_all()
    with pytest.raises(DockerError, match="Cannot connect"):
        await host.stop(RUN, 3)
