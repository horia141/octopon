"""Tests for creating an app."""

from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName
from octopon.core.apps.use_case.create import CreateAppArgs, CreateAppUseCase
from octopon.core.apps.use_case.load import LoadAppArgs, LoadAppUseCase
from octopon.core.testing.world import World


async def test_an_app_belongs_to_the_organisation(world: World) -> None:
    """With what it was given."""
    organisation = await world.create_organisation()

    result = await world.execute(
        CreateAppUseCase,
        CreateAppArgs(
            organisation_ref_id=organisation,
            name=AppName("Groceries"),
            description=AppDescription("What to buy"),
        ),
    )

    app = result.new_app
    assert app.organisation.ref_id == organisation
    assert (app.name, app.description) == (
        AppName("Groceries"),
        AppDescription("What to buy"),
    )
    loaded = await world.execute(
        LoadAppUseCase, LoadAppArgs(organisation_ref_id=organisation, ref_id=app.ref_id)
    )
    assert loaded.app == app


async def test_two_apps_can_have_the_same_name(world: World) -> None:
    """They are still two."""
    organisation = await world.create_organisation()

    first = await world.create_app(organisation, "Groceries")
    second = await world.create_app(organisation, "Groceries")

    assert first != second
