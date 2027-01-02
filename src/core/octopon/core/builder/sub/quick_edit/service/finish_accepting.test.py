"""Tests for putting an accepted quick edit in its app."""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.finish_accepting import (
    FinishAcceptingService,
)
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


class _StoppedError(BaseException):
    """The server stops, so nothing of ours that handles an error runs."""


async def _accepting(edit: AppToEdit, wish: str = "Make it blue") -> EntityId:
    """One that somebody accepted, when nothing else was done yet."""
    ref_id = await edit.start(wish)
    await edit.work(ref_id, a_txt="a")
    async with edit.world.uow() as uow:
        quick_edit = await uow.get_for(QuickEdit).load_by_id(ref_id)
        await uow.get_for(QuickEdit).save(
            quick_edit.start_accepting(edit.world.domain_context())
        )
    return ref_id


async def _finish(edit: AppToEdit, ref_id: EntityId) -> QuickEdit:
    return await FinishAcceptingService(edit.world.ports).do_it(
        edit.world.domain_context(), await edit.entity(ref_id)
    )


@pytest.mark.parametrize("after", [False, True])
@pytest.mark.parametrize("method", ["accept", "remove_branch"])
async def test_we_can_be_stopped_at_any_moment(
    world: World, monkeypatch: pytest.MonkeyPatch, method: str, after: bool
) -> None:
    """It is in the app later, and once."""
    edit = await AppToEdit.make(world)
    ref_id = await _accepting(edit)
    real: Callable[..., Awaitable[Any]] = getattr(world.ports.need_app_source(), method)

    async def stop(*args: Any, **kwargs: Any) -> None:
        if after:
            await real(*args, **kwargs)
        raise _StoppedError

    with monkeypatch.context() as patched:
        patched.setattr(world.ports.need_app_source(), method, stop)
        with pytest.raises(_StoppedError):
            await _finish(edit, ref_id)

    world.time.advance(hours=1)
    quick_edit = await _finish(edit, ref_id)

    assert quick_edit == await edit.entity(ref_id)
    assert quick_edit.stage == QuickEditStage.ACCEPTED
    [title, _] = await edit.history()
    assert title == "Make it blue"


async def test_two_can_do_it_at_the_same_moment(world: World) -> None:
    """Such as somebody, and the job that does what is left."""
    edit = await AppToEdit.make(world)
    ref_id = await _accepting(edit)

    first, second = await asyncio.gather(_finish(edit, ref_id), _finish(edit, ref_id))

    assert first.change_id == second.change_id is not None
    assert len(await edit.history()) == 2


async def test_the_history_says_what_was_asked(world: World) -> None:
    """All of it, by who asked for it, and that an agent did it."""
    edit = await AppToEdit.make(world)
    await _finish(edit, await _accepting(edit, "Make it blue.\nLike the sea."))

    source = world.ports.need_app_source()
    key = (await edit.app_entity()).source_key
    [change, _] = await source.find_changes(key, limit=5)
    assert (change.author, change.title) == ("Ada", "Make it blue.")
    assert change.text == (
        "Make it blue.\nLike the sea.\n\nAn agent made this, in a quick edit."
    )
    assert await source.find_branches(key) == []


async def test_it_is_open_again_if_the_app_is_another_one(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Somebody did something to it that is not a quick edit."""
    edit = await AppToEdit.make(world)
    ref_id = await _accepting(edit)
    async with world.uow() as uow:
        quick_edit = await uow.get_for(QuickEdit).load_by_id(ref_id)
        other = await world.ports.need_app_source().accept(
            (await edit.app_entity()).source_key,
            quick_edit.branch,
            onto=quick_edit.based_on,
            author="Eve",
            message="Mine",
            made_at=world.time.get_current_time(),
        )
        await uow.get_for(QuickEdit).save(
            # As if that had been before it started.
            QuickEdit._new_version(
                quick_edit, world.domain_context(), based_on=type(other)("a" * 40)
            )
        )

    with pytest.raises(InputValidationError, match="cannot be accepted"):
        await _finish(edit, ref_id)

    assert (await edit.entity(ref_id)).stage == QuickEditStage.OPEN


async def test_files_that_stay_behind_are_no_problem(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """They are deleted once a day."""

    async def fail(*_: object) -> None:
        raise OSError("The disk is gone")

    monkeypatch.setattr(world.ports.need_app_source(), "remove_branch", fail)
    edit = await AppToEdit.make(world)
    ref_id = await _accepting(edit)

    assert (await _finish(edit, ref_id)).stage == QuickEditStage.ACCEPTED
    assert f"Could not delete the files of the quick edit {ref_id}" in caplog.text
