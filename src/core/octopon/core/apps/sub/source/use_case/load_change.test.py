"""Tests for loading a change to an app."""

import pytest
from octopon.core.apps.sub.source.app_source import SourceNotFoundError
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.use_case.find_changes import (
    FindAppChangesArgs,
    FindAppChangesUseCase,
)
from octopon.core.apps.sub.source.use_case.load_change import (
    LoadAppChangeArgs,
    LoadAppChangeUseCase,
)
from octopon.core.testing.world import World


@pytest.mark.parametrize("archived", [False, True])
async def test_a_change_has_what_it_did_to_each_file(
    world: World, archived: bool
) -> None:
    """Also in an archived app."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, "Groceries", archived=archived)
    found = await world.execute(
        FindAppChangesUseCase,
        FindAppChangesArgs(organisation_ref_id=organisation, app_ref_id=app, limit=1),
    )

    async def load(change_id: SourceChangeId) -> dict[str, str]:
        result = await world.execute(
            LoadAppChangeUseCase,
            LoadAppChangeArgs(
                organisation_ref_id=organisation, app_ref_id=app, change_id=change_id
            ),
        )
        assert result.diff.change == found.changes[0]
        return {str(it.path): it.lines for it in result.diff.files}

    assert "\n+# Groceries\n" in (await load(found.changes[0].id))["README.md"]
    with pytest.raises(SourceNotFoundError):
        await load(SourceChangeId("0" * 40))
