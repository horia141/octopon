"""Tests for one change to an app that an agent makes."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.public import SourceChangeId
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.testing.config import make_domain_context

_CHANGE = SourceChangeId("a" * 40)


@pytest.fixture()
def quick_edit() -> QuickEdit:
    """One that was just started."""
    return QuickEdit.new_quick_edit(
        make_domain_context(),
        organisation_ref_id=EntityId("1"),
        app_ref_id=EntityId("2"),
        run_ref_id=EntityId("3"),
        started_by_user_ref_id=EntityId("4"),
        wish=QuickEditText("Make it blue"),
        based_on=SourceChangeId("b" * 40),
    ).assign_ref_id(EntityId("12"))


def test_it_starts_open_and_with_nothing_changed(quick_edit: QuickEdit) -> None:
    """Its files have a place of their own."""
    assert quick_edit.stage == QuickEditStage.OPEN
    assert (quick_edit.has_changes, quick_edit.change_id) == (False, None)
    assert str(quick_edit.branch) == "quick-edit-12"


def test_it_is_accepted_in_two_steps(quick_edit: QuickEdit) -> None:
    """Between them it is not in the app yet, and can still turn out not to fit."""
    ctx = make_domain_context()
    with pytest.raises(InputValidationError, match="Nothing changed yet"):
        quick_edit.start_accepting(ctx)

    accepting = quick_edit.take_over(ctx, has_changes=True).start_accepting(ctx)
    assert accepting.stage == QuickEditStage.ACCEPTING
    assert accepting.give_up_accepting(ctx).stage == QuickEditStage.OPEN

    accepted = accepting.finish_accepting(ctx, _CHANGE)
    assert (accepted.stage, accepted.change_id) == (QuickEditStage.ACCEPTED, _CHANGE)


def test_it_can_be_discarded(quick_edit: QuickEdit) -> None:
    """Then it is over."""
    discarded = quick_edit.discard(make_domain_context())
    assert discarded.stage == QuickEditStage.DISCARDED
