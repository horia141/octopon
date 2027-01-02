"""Tests for creating an app."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName
from octopon.core.apps.status import AppStatus
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.use_case.create import CreateAppArgs, CreateAppUseCase
from octopon.core.apps.use_case.find import FindAppsArgs, FindAppsUseCase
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
            template=AppTemplateName("python-cli"),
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


async def test_it_starts_with_the_files_of_its_template(world: World) -> None:
    """In which its name is, and it knows what they are from."""
    organisation = await world.create_organisation()

    result = await world.execute(
        CreateAppUseCase,
        CreateAppArgs(
            organisation_ref_id=organisation,
            name=AppName("My Tool"),
            description=None,
            template=AppTemplateName("python-cli"),
        ),
    )

    app = result.new_app
    template = world.ports.need_app_templates().load(AppTemplateName("python-cli"))
    assert app.status == AppStatus.READY
    assert (app.template, app.template_version) == (template.name, template.version)
    source = world.ports.need_app_source()
    readme = await source.read_file(app.source_key, SourcePath("README.md"))
    assert readme.text is not None
    assert readme.text.startswith("# My Tool\n")
    (change,) = await source.find_changes(app.source_key, limit=10)
    assert change.title == f"Start from Command line program {template.version}"
    assert change.author == "ThoughtForge"


async def test_it_is_not_lost_if_something_goes_wrong(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """It is there, and says that it is not ready."""
    organisation = await world.create_organisation()

    async def fail(*_args: object, **_kwargs: object) -> None:
        raise Exception("the disk is full")

    monkeypatch.setattr(GitAppSource, "create", fail)
    app = await world.create_app(organisation)

    result = await world.execute(
        LoadAppUseCase, LoadAppArgs(organisation_ref_id=organisation, ref_id=app)
    )
    assert result.app.status == AppStatus.CREATING
    assert f"Could not make the source of the app {app}" in caplog.text
    assert "the disk is full" in caplog.text


async def test_there_has_to_be_such_a_template(world: World) -> None:
    """Otherwise there is no app either."""
    organisation = await world.create_organisation()

    with pytest.raises(InputValidationError, match="no template"):
        await world.execute(
            CreateAppUseCase,
            CreateAppArgs(
                organisation_ref_id=organisation,
                name=AppName("Groceries"),
                description=None,
                template=AppTemplateName("made-up"),
            ),
        )

    found = await world.execute(
        FindAppsUseCase,
        FindAppsArgs(organisation_ref_id=organisation, allow_archived=True),
    )
    assert found.apps == []
