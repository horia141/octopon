"""Reading what is the same for every program from the environment."""

from forge.core.env import Env
from forge.core.global_properties import ForgeGlobalProperties
from forge.core.instance import Instance
from forge.core.required_variable import required_variable
from forge.core.universe import Universe


def build_global_properties() -> ForgeGlobalProperties:
    """What the environment says, once the config files are read into it."""
    return ForgeGlobalProperties(
        public_name=required_variable("PUBLIC_NAME"),
        description=required_variable("DESCRIPTION"),
        universe=Universe(required_variable("UNIVERSE")),
        env=Env(required_variable("ENV")),
        instance=Instance(required_variable("INSTANCE")),
        version=required_variable("VERSION"),
    )
