"""Tests for finding out whether ThoughtForge works."""

from unittest.mock import Mock

import pytest
from forge.core.component_properties import ForgeComponentProperties
from forge.core.health.use_case.health_check import (
    HealthCheckArgs,
    HealthCheckResult,
    HealthCheckUseCase,
)
from forge.core.ports import ForgePorts
from forge.core.testing.fake_database_check import FakeDatabaseCheck
from forge.core.testing.global_properties import make_global_properties
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.use_case import GuestSession


@pytest.mark.parametrize("works", [True, False])
async def test_says_whether_the_database_works(works: bool) -> None:
    """If it does not, that is an answer, and not an error."""
    use_case = HealthCheckUseCase(
        ports=ForgePorts(Mock(), FakeDatabaseCheck(works)),
        global_properties=make_global_properties(),
        time_provider=Mock(),
        realm_codec_registry=Mock(),
        concept_registry=Mock(),
        invocation_reader=Mock(),
        auth_token_stamper=Mock(),
    )
    _, result = await use_case.execute(
        GuestSession(ForgeComponentProperties("test", "1"), TraceId.new(), None),
        HealthCheckArgs(),
    )
    assert result == HealthCheckResult(database_works=works)
