"""Tests for whether a quick edit is still open."""

from octopon.core.builder.sub.quick_edit.stage import QuickEditStage


def test_these_are_kept_so_they_stay_what_they_are() -> None:
    """An index of the database knows those that are not over by name too."""
    assert [it.value for it in QuickEditStage] == [
        *("open", "accepting"),
        *("accepted", "discarded"),
    ]
    assert [it.value for it in QuickEditStage.not_over()] == ["open", "accepting"]
