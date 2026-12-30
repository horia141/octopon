"""Tests for reading what is the same for every program."""

import pytest
from forge.core.build_global_properties import build_global_properties
from forge.core.env import Env
from forge.core.global_properties import ForgeGlobalProperties
from forge.core.instance import Instance
from forge.core.universe import Universe


def test_reads_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every part of it."""
    for name, value in {
        "PUBLIC_NAME": "ThoughtForge",
        "DESCRIPTION": "A tool",
        "UNIVERSE": "thoughtforge",
        "ENV": "staging",
        "INSTANCE": "main",
        "VERSION": "1.2.3",
    }.items():
        monkeypatch.setenv(name, value)
    assert build_global_properties() == ForgeGlobalProperties(
        public_name="ThoughtForge",
        description="A tool",
        universe=Universe("thoughtforge"),
        env=Env.STAGING,
        instance=Instance("main"),
        version="1.2.3",
    )
