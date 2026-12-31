"""Tests for changing an app."""

from jupiter.framework.update_action import UpdateAction
from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName
from octopon.core.apps.use_case.load import LoadAppArgs, LoadAppUseCase
from octopon.core.apps.use_case.update import UpdateAppArgs, UpdateAppUseCase
from octopon.core.testing.world import World


async def test_changes_what_it_is_told_to(world: World) -> None:
    """The rest stays."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, "Groceries")

    await world.execute(
        UpdateAppUseCase,
        UpdateAppArgs(
            organisation_ref_id=organisation,
            ref_id=app,
            name=UpdateAction.do_nothing(),
            description=UpdateAction.change_to(AppDescription("What to buy")),
        ),
    )

    result = await world.execute(
        LoadAppUseCase, LoadAppArgs(organisation_ref_id=organisation, ref_id=app)
    )
    assert result.app.name == AppName("Groceries")
    assert result.app.description == AppDescription("What to buy")
