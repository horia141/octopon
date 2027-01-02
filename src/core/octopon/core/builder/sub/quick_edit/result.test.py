"""Tests for what comes out of the agent of a quick edit."""

from jupiter.framework.run.payload import RunPayload
from octopon.core.apps.public import SourceBundle
from octopon.core.builder.sub.quick_edit.result import QuickEditResult
from octopon.core.testing.world import realm_codec_registry


def test_all_of_it_gets_back() -> None:
    """It is the files."""
    result = QuickEditResult(work=SourceBundle.from_bytes(b"the files"))
    realms = realm_codec_registry()

    assert RunPayload.pack(realms, result).unpack(realms, QuickEditResult) == result
