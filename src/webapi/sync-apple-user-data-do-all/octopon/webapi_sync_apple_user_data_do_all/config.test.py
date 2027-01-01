"""Tests for how the program that checks that Apple still knows those who sign in with it configures the framework."""

import os
from pathlib import Path

import octopon.core
import octopon.webapi_sync_apple_user_data_do_all.config
import pytest
from jupiter.framework.appform.cron.execution_mode import CronExecutionMode
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.time_provider import CronRunTimeProvider
from octopon.core.testing.world import World, concept_registry
from octopon.core.users.sub.auth_apple.use_case.sync_user_data_do_all import (
    SyncAppleUserDataDoAllUseCase,
)
from octopon.webapi_sync_apple_user_data_do_all.config import (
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
        *("ALEMBIC_INI_PATH", "ALEMBIC_MIGRATIONS_PATH"),
        *(
            "APPLE_TEAM_ID",
            "APPLE_KEY_ID",
            "APPLE_SERVICES_ID",
            "APPLE_PRIVATE_KEY",
            "APPLE_REFRESH_TOKEN_ENCRYPTION_KEY",
        ),
    ):
        os.environ.pop(name, None)


@pytest.mark.usefixtures("_clean_environment")
def test_the_properties_are_what_the_config_says() -> None:
    """It does its work once and stops, and uses the database of the server."""
    os.environ["BUNDLE_ID"] = "com.example.mobile"
    properties = build_web_api_properties()
    assert properties.execution_mode == CronExecutionMode.START_RUN_STOP
    assert properties.postgres_db_url.startswith("postgresql+asyncpg://octopon:")
    assert properties.alembic_ini_path.is_file()
    assert (properties.alembic_migrations_path / "versions").is_dir()
    assert properties.apple_native_client_id == "com.example.mobile"
    # The real keys are not in git.
    assert properties.apple_refresh_token_encryption_key == "FAKEFAKE"


@pytest.mark.usefixtures("_clean_environment")
def test_the_migrations_can_be_somewhere_else() -> None:
    """As in an image, where a full path says where."""
    os.environ["ALEMBIC_INI_PATH"] = "/migrations/alembic.ini"
    os.environ["ALEMBIC_MIGRATIONS_PATH"] = "/migrations"
    properties = build_web_api_properties()
    assert properties.alembic_ini_path == Path("/migrations/alembic.ini")
    assert properties.alembic_migrations_path == Path("/migrations")


async def test_the_program_does_its_work_once_and_stops(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    """Here nobody can sign in with Apple."""
    caplog.set_level("INFO")
    properties = OctoponWebApiProperties(
        execution_mode=CronExecutionMode.START_RUN_STOP,
        postgres_db_url="postgresql+asyncpg://a",
        alembic_ini_path=Path("/migrations/alembic.ini"),
        alembic_migrations_path=Path("/migrations"),
        apple_team_id="FAKEFAKE",
        apple_key_id="FAKEFAKE",
        apple_services_id="FAKEFAKE",
        apple_native_client_id="com.example.mobile",
        apple_private_key="FAKEFAKE",
        apple_refresh_token_encryption_key="FAKEFAKE",
    )
    form = OctoponWebApiCronForm.build_from_module_root(
        world.ports,
        world.global_properties,
        properties,
        CronRunTimeProvider(),
        ModuleExplorerRealmCodecRegistry.build_from_module_root(octopon.core),
        concept_registry(),
        world.invocation_recorder,
        SyncAppleUserDataDoAllUseCase,
        OctoponExceptionHandler,
        properties.execution_mode,
        octopon.webapi_sync_apple_user_data_do_all.config,
    )

    await form.run([])

    assert "Nobody signs in with Apple here" in caplog.text
