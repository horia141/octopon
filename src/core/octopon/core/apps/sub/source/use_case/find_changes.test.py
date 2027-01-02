"""Tests for finding the changes to an app."""

import pytest
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.change import SourceChange
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.apps.sub.source.use_case.find_changes import (
    FindAppChangesArgs,
    FindAppChangesUseCase,
)
from octopon.core.testing.world import World


@pytest.mark.parametrize("archived", [False, True])
async def test_an_app_starts_with_one_change(world: World, archived: bool) -> None:
    """Which made it from its template."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, archived=archived)

    result = await world.execute(
        FindAppChangesUseCase,
        FindAppChangesArgs(organisation_ref_id=organisation, app_ref_id=app, limit=1),
    )

    assert len(result.changes) == 1
    assert not result.has_more


async def test_it_says_if_there_are_older_ones(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It gives no more than what was asked for, and never fewer than one."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation)

    async def find(
        _source: GitAppSource, _key: AppSourceKey, *, limit: int
    ) -> list[SourceChange]:
        return [
            SourceChange(
                id=SourceChangeId(digit * 40),
                author="Ada",
                made_at=Timestamp.from_unix_timestamp(0),
                title="Something",
                text="",
            )
            for digit in "321"
        ][:limit]

    monkeypatch.setattr(GitAppSource, "find_changes", find)

    for limit, count, has_more in ((2, 2, True), (3, 3, False)):
        result = await world.execute(
            FindAppChangesUseCase,
            FindAppChangesArgs(
                organisation_ref_id=organisation, app_ref_id=app, limit=limit
            ),
        )
        assert (len(result.changes), result.has_more) == (count, has_more)
    with pytest.raises(InputValidationError, match="at least one"):
        await world.execute(
            FindAppChangesUseCase,
            FindAppChangesArgs(
                organisation_ref_id=organisation, app_ref_id=app, limit=0
            ),
        )
