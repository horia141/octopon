"""What is known of the program that something was asked through."""

from dataclasses import dataclass

from jupiter.framework.component_properties import ComponentProperties
from jupiter.framework.value import EnumValue


@dataclass(frozen=True)
class ForgeComponentProperties(ComponentProperties):
    """The program that something was asked through, such as the web API."""

    component: str
    version: str

    def allows(
        self, only_for: list[EnumValue] | None, excluded: list[EnumValue] | None
    ) -> bool:
        """Every program can do everything, as nothing tells them apart yet."""
        return True

    def as_event_source(self) -> str:
        """How it is called in the history of what it changed."""
        return f"{self.component}@{self.version}"
