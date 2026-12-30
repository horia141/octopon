"""Tests for finding out whether ThoughtForge works."""

from unittest.mock import Mock

import pytest
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.testing.sample_context import SampleComponentProperties
from jupiter.framework.use_case import GuestSession
from octopon.core.config import OctoponPorts
from octopon.core.health.use_case.health_check import (
    HealthCheckArgs,
    HealthCheckResult,
    HealthCheckUseCase,
)
from octopon.core.testing.config import FakeDatabaseCheck, make_global_properties


@pytest.mark.parametrize("works", [True, False])
async def test_says_whether_the_database_works(works: bool) -> None:
    """If it does not, that is an answer, and not an error."""
    use_case = HealthCheckUseCase(
        ports=OctoponPorts(Mock(), FakeDatabaseCheck(works)),
        global_properties=make_global_properties(),
        time_provider=Mock(),
        realm_codec_registry=Mock(),
        concept_registry=Mock(),
        invocation_reader=Mock(),
        auth_token_stamper=Mock(),
    )
    _, result = await use_case.execute(
        GuestSession(SampleComponentProperties(), TraceId.new(), None),
        HealthCheckArgs(),
    )
    assert result == HealthCheckResult(database_works=works)
