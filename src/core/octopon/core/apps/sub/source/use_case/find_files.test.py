"""Tests for finding what is in a folder of an app."""

import pytest
from octopon.core.apps.sub.source.app_source import SourceNotFoundError
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.apps.sub.source.use_case.find_files import (
    FindAppFilesArgs,
    FindAppFilesUseCase,
)
from octopon.core.testing.world import World


@pytest.mark.parametrize("archived", [False, True])
async def test_a_folder_has_folders_and_files(world: World, archived: bool) -> None:
    """Also the top one, and also in an archived app."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, archived=archived)

    async def find(folder: SourcePath) -> list[tuple[str, bool]]:
        result = await world.execute(
            FindAppFilesUseCase,
            FindAppFilesArgs(
                organisation_ref_id=organisation, app_ref_id=app, folder=folder
            ),
        )
        return [(str(it.path), it.is_folder) for it in result.entries]

    top = await find(SourcePath.top())
    assert ("spec", True) in top
    assert ("README.md", False) in top
    assert ("spec/README.md", False) in await find(SourcePath("spec"))
    with pytest.raises(SourceNotFoundError, match="no folder nowhere"):
        await find(SourcePath("nowhere"))


async def test_an_app_that_is_not_ready_has_no_files(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Not before it has all of them."""

    async def fail(*_args: object, **_kwargs: object) -> None:
        raise Exception("the disk is full")

    organisation = await world.create_organisation()
    monkeypatch.setattr(GitAppSource, "create", fail)
    app = await world.create_app(organisation)

    with pytest.raises(SourceNotFoundError, match="not ready"):
        await world.execute(
            FindAppFilesUseCase,
            FindAppFilesArgs(
                organisation_ref_id=organisation,
                app_ref_id=app,
                folder=SourcePath.top(),
            ),
        )
