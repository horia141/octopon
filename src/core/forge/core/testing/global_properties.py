"""Global properties for tests."""

from forge.core.env import Env
from forge.core.global_properties import ForgeGlobalProperties
from forge.core.instance import Instance
from forge.core.universe import Universe


def make_global_properties(env: Env = Env.LOCAL) -> ForgeGlobalProperties:
    """Those of a developer's machine, unless told otherwise."""
    return ForgeGlobalProperties(
        public_name="ThoughtForge",
        description="A tool",
        universe=Universe("dev"),
        env=env,
        instance=Instance("test"),
        version="1.2.3",
    )
