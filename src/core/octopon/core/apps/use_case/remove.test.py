"""Tests for deleting an app."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.use_case.archive import ArchiveAppArgs, ArchiveAppUseCase
from octopon.core.apps.use_case.find import FindAppsArgs, FindAppsUseCase
from octopon.core.apps.use_case.remove import RemoveAppArgs, RemoveAppUseCase
from octopon.core.testing.world import World


async def test_an_app_is_deleted_only_once_it_is_archived(world: World) -> None:
    """Then it is gone for good, and the others stay."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, "Groceries")
    other = await world.create_app(organisation, "Shop")
    args = RemoveAppArgs(organisation_ref_id=organisation, ref_id=app)

    with pytest.raises(InputValidationError, match="Archive"):
        await world.execute(RemoveAppUseCase, args)

    await world.execute(
        ArchiveAppUseCase, ArchiveAppArgs(organisation_ref_id=organisation, ref_id=app)
    )
    await world.execute(RemoveAppUseCase, args)

    result = await world.execute(
        FindAppsUseCase,
        FindAppsArgs(organisation_ref_id=organisation, allow_archived=True),
    )
    assert [found.ref_id for found in result.apps] == [other]
    # And so is its source.
    assert await world.ports.need_app_source().find_all() == [
        found.source_key for found in result.apps
    ]


async def test_an_app_is_gone_also_if_its_source_cannot_be_deleted(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """What is left over goes later, by itself."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, archived=True)

    async def fail(*_args: object) -> None:
        raise Exception("the disk is gone")

    monkeypatch.setattr(GitAppSource, "remove", fail)
    await world.execute(
        RemoveAppUseCase, RemoveAppArgs(organisation_ref_id=organisation, ref_id=app)
    )

    result = await world.execute(
        FindAppsUseCase,
        FindAppsArgs(organisation_ref_id=organisation, allow_archived=True),
    )
    assert result.apps == []
    assert f"Could not delete the source of the app {app}" in caplog.text
