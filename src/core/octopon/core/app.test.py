"""Tests for what asks something of ThoughtForge."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.app import (
    AppComponent,
    AppComponentDatabaseDecoder,
    AppComponentDatabaseEncoder,
    AppVersion,
    AppVersionDatabaseDecoder,
    AppVersionDatabaseEncoder,
)


def test_the_app_is_a_component_of_its_own() -> None:
    """And a background job is named after its use case."""
    assert AppComponent.app().is_app()
    job = AppComponent.from_use_case_class_name("CleanUpUseCase")
    assert not job.is_app()
    assert str(job) == "CleanUp"


def test_a_job_is_a_use_case() -> None:
    """Its class says so."""
    with pytest.raises(InputValidationError, match="must end with 'UseCase'"):
        AppComponent.from_use_case_class_name("CleanUp")


@pytest.mark.parametrize("name", ["", "cleanUp", "Clean Up", "CleanUp\n"])
def test_a_component_is_in_camel_case(name: str) -> None:
    """As the names of classes are."""
    with pytest.raises(InputValidationError, match="Invalid app component"):
        AppComponent(name)


@pytest.mark.parametrize("version", ["", "1", "1.2", "1.2.x", "v1.2.3", "1.2.3\n"])
def test_a_version_has_three_numbers(version: str) -> None:
    """And nothing else."""
    assert str(AppVersion("1.20.3")) == "1.20.3"
    with pytest.raises(InputValidationError, match="Invalid version"):
        AppVersion(version)


def test_are_kept_as_they_are_written() -> None:
    """And read back the same."""
    job = AppComponent("CleanUp")
    assert AppComponentDatabaseEncoder().encode(job) == "CleanUp"
    assert AppComponentDatabaseDecoder().decode("CleanUp") == job
    version = AppVersion("1.2.3")
    assert AppVersionDatabaseEncoder().encode(version) == "1.2.3"
    assert AppVersionDatabaseDecoder().decode("1.2.3") == version
