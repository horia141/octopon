"""Tests for trying again to make the source of an app."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.root import App
from octopon.core.apps.status import AppStatus
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.use_case.finish import FinishAppArgs, FinishAppUseCase
from octopon.core.apps.use_case.load import LoadAppArgs, LoadAppUseCase
from octopon.core.testing.world import World


async def _fail(*_args: object, **_kwargs: object) -> None:
    raise Exception("the disk is full")


async def _load(world: World, args: FinishAppArgs) -> App:
    result = await world.execute(
        LoadAppUseCase,
        LoadAppArgs(organisation_ref_id=args.organisation_ref_id, ref_id=args.ref_id),
    )
    return result.app


async def _unfinished(
    world: World, monkeypatch: pytest.MonkeyPatch, organisation: EntityId
) -> FinishAppArgs:
    """An app where something went wrong."""
    with monkeypatch.context() as patched:
        patched.setattr(GitAppSource, "create", _fail)
        app = await world.create_app(organisation)
    return FinishAppArgs(organisation_ref_id=organisation, ref_id=app)


async def test_it_is_ready_if_it_works_this_time(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Once more changes nothing."""
    organisation = await world.create_organisation()
    args = await _unfinished(world, monkeypatch, organisation)
    assert (await _load(world, args)).status == AppStatus.CREATING

    await world.execute(FinishAppUseCase, args)
    app = await _load(world, args)
    assert app.status == AppStatus.READY
    assert await world.ports.need_app_source().exists(app.source_key)

    await world.execute(FinishAppUseCase, args)
    assert await _load(world, args) == app


async def test_it_says_so_if_it_does_not(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Without what went wrong, which is in the log."""
    organisation = await world.create_organisation()
    args = await _unfinished(world, monkeypatch, organisation)
    monkeypatch.setattr(GitAppSource, "create", _fail)
    caplog.clear()

    with pytest.raises(InputValidationError, match="did not work either") as raised:
        await world.execute(FinishAppUseCase, args)

    assert "disk" not in str(raised.value)
    assert "the disk is full" in caplog.text
    assert (await _load(world, args)).status == AppStatus.CREATING
