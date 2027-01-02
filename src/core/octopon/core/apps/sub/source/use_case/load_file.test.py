"""Tests for loading a file of an app."""

import pytest
from octopon.core.apps.sub.source.app_source import SourceNotFoundError
from octopon.core.apps.sub.source.content import SourceContent
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.apps.sub.source.use_case.load_file import (
    LoadAppFileArgs,
    LoadAppFileUseCase,
)
from octopon.core.testing.world import World


@pytest.mark.parametrize("archived", [False, True])
async def test_a_file_has_its_text(world: World, archived: bool) -> None:
    """Also in an archived app. A folder is no file."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, "Groceries", archived=archived)

    def args(path: str) -> LoadAppFileArgs:
        return LoadAppFileArgs(
            organisation_ref_id=organisation, app_ref_id=app, path=SourcePath(path)
        )

    result = await world.execute(LoadAppFileUseCase, args("README.md"))

    assert result.file.content == SourceContent.TEXT
    assert result.file.text.startswith("# Groceries\n")
    for path in ("spec", "nowhere.md", ""):
        with pytest.raises(SourceNotFoundError, match="There is no file"):
            await world.execute(LoadAppFileUseCase, args(path))
