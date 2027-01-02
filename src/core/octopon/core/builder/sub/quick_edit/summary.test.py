"""Tests for what people see of a quick edit."""

from dataclasses import replace

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.run import Run
from jupiter.framework.run.status import RunStatus
from octopon.core.apps.public import SourceChangeId
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.summary import QuickEditSummary
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.testing.config import make_domain_context
from octopon.core.users.public import UserName


def _summary(stage: QuickEditStage, status: RunStatus) -> QuickEditSummary:
    ctx = make_domain_context()
    quick_edit = QuickEdit.new_quick_edit(
        ctx,
        organisation_ref_id=EntityId("1"),
        app_ref_id=EntityId("2"),
        run_ref_id=EntityId("3"),
        started_by_user_ref_id=EntityId("4"),
        wish=QuickEditText("Make it blue"),
        based_on=SourceChangeId("b" * 40),
    )
    run = Run.new_run(ctx, "StartQuickEditUseCase", 5.0)
    return QuickEditSummary.of(
        replace(quick_edit, stage=stage),
        replace(run, status=status, problem="It broke", cost_usd=1.5),
        UserName("Ada"),
    )


@pytest.mark.parametrize(
    "run_status", [it for it in RunStatus if it != RunStatus.ENDED]
)
def test_while_it_is_open_it_is_as_far_as_its_agent(run_status: RunStatus) -> None:
    """Every way that an agent can be has a word."""
    summary = _summary(QuickEditStage.OPEN, run_status)

    expected = {
        RunStatus.QUEUED: QuickEditStatus.WAITING,
        RunStatus.IDLE: QuickEditStatus.READY,
    }
    assert summary.status == expected.get(
        run_status,
        QuickEditStatus(run_status.value) if run_status not in expected else None,
    )
    assert summary.problem == ("It broke" if run_status == RunStatus.FAILED else None)


@pytest.mark.parametrize(
    ("stage", "run_status", "status"),
    [
        (QuickEditStage.ACCEPTING, RunStatus.IDLE, QuickEditStatus.ACCEPTED),
        (QuickEditStage.ACCEPTED, RunStatus.ENDED, QuickEditStatus.ACCEPTED),
        (QuickEditStage.DISCARDED, RunStatus.ENDED, QuickEditStatus.DISCARDED),
    ],
)
def test_once_it_is_over_it_says_how(
    stage: QuickEditStage, run_status: RunStatus, status: QuickEditStatus
) -> None:
    """What it did cost is still there."""
    summary = _summary(stage, run_status)

    assert (summary.status, summary.problem) == (status, None)
    assert (summary.cost_usd, summary.cost_limit_usd) == (1.5, 5.0)
    assert (str(summary.started_by), str(summary.wish)) == ("Ada", "Make it blue")
