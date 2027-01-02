"""Tests for a change to the source of an app."""

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.realm.realm import WebRealm
from octopon.core.apps.sub.source.change import SourceChange
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.testing.codecs import encoded_in


def test_a_site_gets_who_when_and_why() -> None:
    """With the id to ask for more."""
    change = SourceChange(
        id=SourceChangeId("a" * 40),
        author="Ada",
        made_at=Timestamp.from_unix_timestamp(0),
        title="Add a button",
        text="People asked for it.",
    )

    sent = encoded_in(change, WebRealm)

    assert isinstance(sent, dict)
    assert sent["id"] == "a" * 40
    assert sent["author"] == "Ada"
    assert str(sent["made_at"]).startswith("1970-01-01")
    assert (sent["title"], sent["text"]) == ("Add a button", "People asked for it.")
