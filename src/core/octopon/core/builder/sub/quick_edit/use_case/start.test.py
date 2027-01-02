"""Tests for starting a quick edit."""

import asyncio
from pathlib import Path

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.apps.public import AppName, SourceBranch, SourceBundle
from octopon.core.builder.sub.quick_edit.brief import QuickEditBrief
from octopon.core.builder.sub.quick_edit.result import QuickEditResult
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.builder.sub.quick_edit.use_case.start import StartQuickEditUseCase
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


def _brief(source: SourceBundle | None = None) -> QuickEditBrief:
    return QuickEditBrief(
        quick_edit_ref_id=EntityId("1"),
        app_name=AppName("Groceries"),
        wish=QuickEditText("Make it blue"),
        branch=SourceBranch("quick-edit-1"),
        source=source,
    )


async def test_an_agent_gets_to_work_on_it(world: World) -> None:
    """The app stays as it was, and the quick edit says what is different."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    assert (await edit.load(ref_id)).status == QuickEditStatus.WAITING

    start = await edit.begin_work(ref_id)
    assert (await edit.load(ref_id)).status == QuickEditStatus.WORKING

    await edit.end_work(ref_id, start, files={"a_txt": "a"})
    quick_edit = await edit.load(ref_id)
    assert (quick_edit.status, quick_edit.has_changes) == (QuickEditStatus.READY, True)
    assert (quick_edit.cost_usd, quick_edit.cost_limit_usd) == (0.5, 5.0)
    assert await edit.changed(ref_id) == ["a.txt"]
    assert len(await edit.history()) == 1


async def test_the_next_worker_goes_on_from_there(world: World) -> None:
    """Also after it was stopped, or something went wrong."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    ends = (AgentTurnEnd.STOPPED, AgentTurnEnd.FAILED, AgentTurnEnd.DONE)
    for number, end in enumerate(ends):
        start = await edit.begin_work(ref_id)
        await edit.end_work(ref_id, start, end=end, files={f"f{number}_txt": "x"})
        await edit.say(ref_id, "Go on")

    assert await edit.changed(ref_id) == ["f0.txt", "f1.txt", "f2.txt"]


async def test_two_at_the_same_moment_make_one(world: World) -> None:
    """The second is told that there is one."""
    edit = await AppToEdit.make(world)

    results = await asyncio.gather(
        *(edit.start() for _ in range(4)), return_exceptions=True
    )

    failed = [it for it in results if isinstance(it, InputValidationError)]
    assert len(failed) == 3
    assert "open quick edit of this app already" in str(failed[0])


async def test_there_can_be_another_one_once_it_is_over(world: World) -> None:
    """Which starts from what the app is by then."""
    edit = await AppToEdit.make(world)
    first = await edit.start()
    await edit.work(first, a_txt="a")
    await edit.accept(first)

    second = await edit.start()
    await edit.work(second, b_txt="b")

    assert await edit.changed(second) == ["b.txt"]


async def test_only_an_app_that_is_ready_can_be_changed(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """And that is not archived."""

    async def fail(*_args: object, **_kwargs: object) -> None:
        raise OSError("The disk is gone")

    organisation = await world.create_organisation()
    archived = await world.create_app(organisation, archived=True)
    with pytest.raises(InputValidationError, match="Restore the app"):
        await AppToEdit(world, organisation, archived).start()

    with monkeypatch.context() as patched:
        patched.setattr(world.ports.need_app_source(), "create", fail)
        unfinished = await world.create_app(organisation, "Shop")
    with pytest.raises(InputValidationError, match="not ready yet"):
        await AppToEdit(world, organisation, unfinished).start()


async def test_only_members_can_start_one(world: World) -> None:
    """To anybody else there is no such app, nor is there one in another organisation."""
    edit = await AppToEdit.make(world)
    with pytest.raises(EntityNotFoundError):
        await edit.start(as_user=(await world.grace()).ref_id)
    with pytest.raises(EntityNotFoundError):
        await AppToEdit(world, await world.create_organisation(), edit.app).start()


async def test_what_comes_after_it_is_over_does_not_count(world: World) -> None:
    """A worker can say something just when somebody discards it."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id, a_txt="a")
    await edit.discard(ref_id)
    brief = _brief()
    brief = QuickEditBrief(**{**vars(brief), "quick_edit_ref_id": ref_id})

    async with world.uow() as uow:
        await StartQuickEditUseCase.apply(
            world.ports,
            uow,
            world.domain_context(),
            brief,
            QuickEditResult(work=SourceBundle.from_bytes(b"anything")),
        )

    assert await edit.changed(ref_id) == []


async def test_the_agent_is_told_what_was_asked(tmp_path: Path) -> None:
    """In the same words, and how to go about it. It cannot do anything without the app."""
    assert StartQuickEditUseCase.first_prompt(_brief()) == "Make it blue"
    instructions = StartQuickEditUseCase.options(_brief(), tmp_path).instructions
    assert "approve by looking at the result" in instructions
    with pytest.raises(Exception, match="no app to work on"):
        await StartQuickEditUseCase.set_up(_brief(), tmp_path)
