"""Tests for putting every accepted quick edit in its app."""

import pytest
from octopon.core.builder.sub.quick_edit.service.finish_accepting_do_all import (
    FinishAcceptingDoAllService,
)
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_each_is_done_but_one_that_fails(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Those that are open are left alone. The log says which one failed."""
    edits = [
        AppToEdit(world, organisation, await world.create_app(organisation))
        for organisation in [await world.create_organisation() for _ in range(3)]
    ]
    ref_ids = [await edit.start() for edit in edits]
    for edit, ref_id in zip(edits, ref_ids, strict=True):
        await edit.work(ref_id, a_txt="a")
    source = world.ports.need_app_source()
    accept = source.accept

    async def fail(*_args: object, **_kwargs: object) -> None:
        raise OSError("The disk is gone")

    with monkeypatch.context() as patched:
        patched.setattr(world.ports.need_app_source(), "accept", fail)
        for edit, ref_id in zip(edits[:2], ref_ids[:2], strict=True):
            await edit.accept(ref_id)
    broken = (await edits[0].app_entity()).source_key

    async def fail_for_one(key, *args, **kwargs):  # type: ignore[no-untyped-def]
        if key == broken:
            raise OSError("The disk is gone")
        return await accept(key, *args, **kwargs)

    caplog.clear()
    service = FinishAcceptingDoAllService(world.ports)
    with monkeypatch.context() as patched:
        patched.setattr(world.ports.need_app_source(), "accept", fail_for_one)
        assert await service.do_it(world.domain_context()) == 1

    assert [
        (await edit.entity(ref_id)).stage
        for edit, ref_id in zip(edits, ref_ids, strict=True)
    ] == [QuickEditStage.ACCEPTING, QuickEditStage.ACCEPTED, QuickEditStage.OPEN]
    assert f"Could not accept the quick edit {ref_ids[0]}" in caplog.text

    assert await service.do_it(world.domain_context()) == 1
    assert await service.do_it(world.domain_context()) == 0
