"""Tests for a change with what it did to each file."""

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.realm.realm import WebRealm
from octopon.core.apps.sub.source.change import SourceChange
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.diff import SourceDiff
from octopon.core.testing.codecs import encoded_in


def test_a_site_gets_both() -> None:
    """A change can also do nothing to any file."""
    change = SourceChange(
        id=SourceChangeId("a" * 40),
        author="Ada",
        made_at=Timestamp.from_unix_timestamp(0),
        title="Nothing",
        text="",
    )

    sent = encoded_in(SourceDiff(change=change, files=[]), WebRealm)

    assert sent == {"change": encoded_in(change, WebRealm), "files": []}
