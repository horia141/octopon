"""What is the same for every program of a copy of ThoughtForge."""

from dataclasses import dataclass

from forge.core.env import Env
from forge.core.instance import Instance
from forge.core.universe import Universe
from jupiter.framework.global_properties import GlobalProperties
from jupiter.framework.value import EnumValue


@dataclass(frozen=True)
class ForgeGlobalProperties(GlobalProperties):
    """What every program knows about the copy of ThoughtForge it is a part of."""

    public_name: str
    description: str
    universe: Universe
    env: Env
    instance: Instance
    version: str

    def allows(
        self, only_for: list[EnumValue] | None, excluded: list[EnumValue] | None
    ) -> bool:
        """Whether something that is only for some environments is there in this one."""
        return (only_for is None or self.env in only_for) and (
            excluded is None or self.env not in excluded
        )
