"""Tests for what the agent of a quick edit gets."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.payload import RunPayload
from octopon.core.apps.public import AppName, SourceBranch, SourceBundle
from octopon.core.builder.sub.quick_edit.brief import QuickEditBrief
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.testing.world import realm_codec_registry


def test_all_of_it_gets_to_the_worker() -> None:
    """Also the files."""
    brief = QuickEditBrief(
        quick_edit_ref_id=EntityId("12"),
        app_name=AppName("Groceries"),
        wish=QuickEditText("Make it blue"),
        branch=SourceBranch("quick-edit-12"),
        source=SourceBundle.from_bytes(b"the files"),
    )
    realms = realm_codec_registry()

    assert RunPayload.pack(realms, brief).unpack(realms, QuickEditBrief) == brief
