"""Tests for accepting a quick edit."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.public import SourceMovedError
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_it_is_one_change_of_the_app_then(world: World) -> None:
    """Whatever it took to get there."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id, a_txt="a")
    await edit.say(ref_id, "And b")
    await edit.work(ref_id, b_txt="b")

    change_id = (await edit.accept(ref_id)).change_id

    quick_edit = await edit.load(ref_id)
    assert quick_edit.status == QuickEditStatus.ACCEPTED
    assert quick_edit.change_id == change_id is not None
    [title, _] = await edit.history()
    assert title == "Make it blue"
    with pytest.raises(InputValidationError, match="is over"):
        await edit.accept(ref_id)


async def test_there_has_to_be_something_to_accept(world: World) -> None:
    """And the agent may not be at it."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    with pytest.raises(InputValidationError, match="Stop it first"):
        await edit.accept(ref_id)
    await edit.work(ref_id)
    with pytest.raises(InputValidationError, match="Nothing changed"):
        await edit.accept(ref_id)


async def test_it_is_not_lost_if_something_goes_wrong(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """It is accepted, and in the app later. Until then there is no other quick edit."""

    async def fail(*_args: object, **_kwargs: object) -> None:
        raise OSError("The disk is gone")

    monkeypatch.setattr(world.ports.need_app_source(), "accept", fail)
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id, a_txt="a")

    assert (await edit.accept(ref_id)).change_id is None

    assert (await edit.load(ref_id)).status == QuickEditStatus.ACCEPTED
    assert f"Could not accept the quick edit {ref_id}" in caplog.text
    with pytest.raises(InputValidationError, match="already"):
        await edit.start()


async def test_it_says_if_the_app_is_another_one_now(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Then it can only be discarded."""

    async def moved(*_args: object, **_kwargs: object) -> None:
        raise SourceMovedError("It moved")

    monkeypatch.setattr(world.ports.need_app_source(), "accept", moved)
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id, a_txt="a")

    with pytest.raises(InputValidationError, match="cannot be accepted"):
        await edit.accept(ref_id)

    assert (await edit.load(ref_id)).status == QuickEditStatus.READY
    await edit.discard(ref_id)
