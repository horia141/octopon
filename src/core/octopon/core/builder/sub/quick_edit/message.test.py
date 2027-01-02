"""Tests for something that a member said in a quick edit."""

from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from octopon.core.builder.sub.quick_edit.message import QuickEditMessage
from octopon.core.testing.world import realm_codec_registry
from octopon.core.users.public import UserName


def test_it_says_who_said_what_and_whether_the_agent_knows() -> None:
    """In what the sites get."""
    message = QuickEditMessage(
        number=2,
        said_by=UserName("Ada"),
        said_at=DEFAULT_TEST_TIME,
        kind=RunCommandKind.SAY,
        text="And red",
        question_id=None,
        status=RunCommandStatus.WAITING,
    )

    encoded = realm_codec_registry().db_encode(message)

    assert isinstance(encoded, dict)
    assert (encoded["said_by"], encoded["status"]) == ("Ada", "waiting")
