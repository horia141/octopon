"""Tests for who a request is from, if that does not matter."""

import pytest
from forge.core.component_properties import ForgeComponentProperties
from forge.webapi.guest_session import guest_session
from forge.webapi.testing.make_request import make_request
from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.base.trace_id import TRACE_ID_HEADER, TraceId


def test_takes_what_the_request_says() -> None:
    """The token, and what to find it by in the logs."""
    trace_id = TraceId.new()
    session = guest_session(
        make_request(
            {
                "Authorization": "Bearer abc",
                TRACE_ID_HEADER: trace_id.the_trace_id,
            }
        ),
        "1.2.3",
    )
    assert session.auth_token_ext == AuthTokenExt("abc")
    assert session.trace_id == trace_id
    assert session.component_properties == ForgeComponentProperties("webapi", "1.2.3")


@pytest.mark.parametrize(
    "headers",
    [{}, {"Authorization": "Basic abc"}, {"Authorization": "Bearer"}],
    ids=["none", "another-kind", "empty"],
)
def test_does_without_a_token(headers: dict[str, str]) -> None:
    """Somebody who is not signed in can ask too."""
    assert guest_session(make_request(headers), "1").auth_token_ext is None
