"""Tests for how the program that finishes apps configures the framework."""

import os
from pathlib import Path

import octopon.core
import octopon.webapi_finish_apps_do_all.config
import pytest
from jupiter.framework.appform.cron.execution_mode import CronExecutionMode
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.time_provider import CronRunTimeProvider
from octopon.core.apps.use_case.finish_do_all import FinishAppsDoAllUseCase
from octopon.core.testing.world import World, concept_registry
from octopon.webapi_finish_apps_do_all.config import (
    OctoponExceptionHandler,
    OctoponWebApiCronForm,
    OctoponWebApiProperties,
    build_web_api_properties,
)


@pytest.fixture()
def _clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """An environment that is thrown away, with nothing of the config in it."""
    monkeypatch.setattr(os, "environ", os.environ.copy())
    for name in (
        *("WEBAPI_CRON_EXECUTION_MODE", "POSTGRES_DB_URL"),
        *("ALEMBIC_INI_PATH", "ALEMBIC_MIGRATIONS_PATH", "APP_SOURCES_PATH"),
        "TEMPLATES_PATH",
    ):
        os.environ.pop(name, None)


@pytest.mark.usefixtures("_clean_environment")
def test_the_properties_are_what_the_config_says() -> None:
    """It does its work once and stops, and uses the database of the server."""
    properties = build_web_api_properties()
    assert properties.execution_mode == CronExecutionMode.START_RUN_STOP
    assert properties.postgres_db_url.startswith("postgresql+asyncpg://octopon:")
    assert properties.alembic_ini_path.is_file()
    assert (properties.alembic_migrations_path / "versions").is_dir()
    assert (properties.templates_path / "empty").is_dir()
    # Where run:srv puts it, for the instance dev.
    assert properties.app_sources_path == (
        properties.alembic_migrations_path.resolve().parents[2]
        / ".build-cache/run/dev/appsources"
    )


@pytest.mark.usefixtures("_clean_environment")
def test_the_folders_can_be_somewhere_else() -> None:
    """As in an image, where a full path says where."""
    os.environ["ALEMBIC_INI_PATH"] = "/migrations/alembic.ini"
    os.environ["ALEMBIC_MIGRATIONS_PATH"] = "/migrations"
    os.environ["APP_SOURCES_PATH"] = "/appsources"
    os.environ["TEMPLATES_PATH"] = "/templates"
    properties = build_web_api_properties()
    assert properties.alembic_ini_path == Path("/migrations/alembic.ini")
    assert properties.alembic_migrations_path == Path("/migrations")
    assert properties.app_sources_path == Path("/appsources")
    assert properties.templates_path == Path("/templates")


async def test_the_program_does_its_work_once_and_stops(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    """Here there are no apps."""
    caplog.set_level("INFO")
    properties = OctoponWebApiProperties(
        execution_mode=CronExecutionMode.START_RUN_STOP,
        postgres_db_url="postgresql+asyncpg://a",
        alembic_ini_path=Path("/migrations/alembic.ini"),
        alembic_migrations_path=Path("/migrations"),
        app_sources_path=Path("/appsources"),
        templates_path=Path("/templates"),
    )
    form = OctoponWebApiCronForm.build_from_module_root(
        world.ports,
        world.global_properties,
        properties,
        CronRunTimeProvider(),
        ModuleExplorerRealmCodecRegistry.build_from_module_root(octopon.core),
        concept_registry(),
        world.invocation_recorder,
        FinishAppsDoAllUseCase,
        OctoponExceptionHandler,
        properties.execution_mode,
        octopon.webapi_finish_apps_do_all.config,
    )

    await form.run([])

    assert "Finished 0 apps" in caplog.text
