"""Tests for what is known of a program."""

from forge.core.component_properties import ForgeComponentProperties
from forge.core.env import Env


def test_history_has_its_name_and_version() -> None:
    """So that a change can be traced to a release."""
    properties = ForgeComponentProperties("webapi", "1.2.3")
    assert properties.as_event_source() == "webapi@1.2.3"


def test_can_do_everything() -> None:
    """Whatever it is asked."""
    properties = ForgeComponentProperties("webapi", "1.2.3")
    assert properties.allows(None, None)
    assert properties.allows([Env.LOCAL], [Env.LOCAL])
