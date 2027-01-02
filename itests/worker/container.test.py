"""Tests for what an agent can get at from its container, and that it can work in there."""

import json
import os
import re
import subprocess
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Page, expect

from itests.helpers import (
    create_app,
    create_organisation,
    sign_up_and_go_on,
    start_quick_edit,
)

INSTANCE = os.environ["ITEST_INSTANCE"]

pytestmark = pytest.mark.skipif(
    os.environ["ITEST_AGENT_HOST"] != "docker",
    reason="Agents work in plain processes here",
)

# Asks Redis for several things, and says for each whether it may.
ASK_REDIS = """
import os, sys
from redis import Redis
from redis.exceptions import RedisError

mine = f"run:{os.environ['RUN_REF_ID']}"
known = {"username": os.environ["RUN_BUS_USER"], "password": os.environ["RUN_BUS_PASSWORD"]}
for login, *command in [
    (known, "XREAD", "STREAMS", f"{mine}:in", "0"),
    (known, "XREVRANGE", f"{mine}:out", "+", "-"),
    (known, "XADD", f"{mine}:in", "*", "message", "hello"),
    (known, "XREAD", "STREAMS", "run:999:in", "0"),
    (known, "XREVRANGE", "run:999:out", "+", "-"),
    (known, "KEYS", "*"),
    (known, "ACL", "LIST"),
    ({}, "XREAD", "STREAMS", f"{mine}:in", "0"),
]:
    try:
        Redis.from_url(os.environ["REDIS_URL"], **login).execute_command(*command)
        print("yes")
    except RedisError as err:
        print("no")
"""

# Tries to get to addresses and ports, and says which of them it did.
TRY_PLACES = """
import socket, sys

for place in sys.argv[1:]:
    host, port = place.rsplit(":", 1)
    try:
        socket.create_connection((host, int(port)), timeout=2).close()
        print(place)
    except OSError:
        pass
"""


def _docker(*args: str) -> str:
    return subprocess.run(
        ["docker", *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def _containers() -> list[str]:
    """Those that agents work in now."""
    return _docker(
        "ps", "--format={{.Names}}", f"--filter=name=^octopon-{INSTANCE}-run-"
    ).splitlines()


def _python(container: str, code: str, *args: str) -> list[str]:
    """Run something as the agent could, and give the lines that it prints."""
    return _docker(
        *("exec", container, "/opt/octopon/venv/bin/python", "-c", code, *args)
    ).splitlines()


def _get(container: str, url: str) -> str:
    """How a website answers, or the proxy before it."""
    return _docker(
        *("exec", container, "bash", "-c"),
        f"curl --silent --max-time 20 --output /dev/null "
        f"--write-out '%{{http_connect}} %{{http_code}}' {url} || true",
    )


def test_an_agent_gets_its_work_done_and_at_nothing_else(page: Page) -> None:
    """All of it while it works, in one container."""
    sign_up_and_go_on(page, "Ivy")
    create_organisation(page)
    create_app(page, "Groceries")
    start_quick_edit(page, "Write the total, slowly")
    expect(page.get_by_text("I will only pretend to do this.")).to_be_visible(
        timeout=30_000
    )
    [container] = _containers()

    # It is not root, and has nothing of the machine.
    assert _docker("exec", container, "id", "--user") == "1000"
    [known] = json.loads(_docker("inspect", container))
    assert [mount["Name"] for mount in known["Mounts"]] == [
        f"octopon-{INSTANCE}-sockets"
    ]

    # It hears and says what is for its own run, and nothing else.
    assert _python(container, ASK_REDIS) == ["yes"] * 2 + ["no"] * 6

    # It gets to no database, whichever way it tries.
    gateway = _docker(
        *("network", "inspect", "bridge"),
        "--format={{range .IPAM.Config}}{{.Gateway}}{{end}}",
    )
    databases = [
        os.environ["ITEST_POSTGRES_URL"],
        os.environ["ITEST_REDIS_URL"],
    ]
    hosts = ["127.0.0.1", gateway, "host.docker.internal"]
    places = [f"{host}:{urlsplit(url).port}" for url in databases for host in hosts]
    inside = _docker(
        *("inspect", f"octopon-{INSTANCE}-postgres"),
        "--format={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
    )
    assert _python(container, TRY_PLACES, f"{inside}:5432", *places) == []

    # It gets to the places on the list, and nowhere else.
    assert _get(container, "https://pypi.org/simple/pip/") == "200 200"
    assert _get(container, "https://example.com/") == "403 000"
    assert _get(container, "http://example.com/") == "000 405"
    assert _get(container, "--noproxy '*' https://pypi.org/simple/pip/") == "000 000"

    # And it still does its work.
    expect(page.get_by_title("How far it is")).to_have_text("Ready", timeout=60_000)
    changed = page.get_by_role("region", name=re.compile("^What changed in PRETEND"))
    expect(changed).to_contain_text("+Write the total, slowly")


def test_an_agent_whose_container_is_gone_goes_on_in_another(page: Page) -> None:
    """Nobody has to do anything, or reload the page."""
    before = _containers()
    sign_up_and_go_on(page, "Ivy")
    create_organisation(page)
    create_app(page, "Groceries")
    start_quick_edit(page, "Write the total, slowly")
    begins = page.get_by_text("I will only pretend to do this.")
    expect(begins).to_be_visible(timeout=30_000)
    [container] = set(_containers()) - set(before)

    _docker("kill", container)

    expect(begins).to_have_count(2, timeout=30_000)
    expect(page.get_by_title("How far it is")).to_have_text("Ready", timeout=60_000)
    [another] = set(_containers()) - set(before)
    assert another != container
