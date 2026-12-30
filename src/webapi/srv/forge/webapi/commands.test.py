"""Tests for how each kind of use case is served."""

from typing import Any
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from forge.core.testing.global_properties import make_global_properties
from forge.webapi.commands import (
    ForgeGuestMutationCommand,
    ForgeGuestReadonlyCommand,
    ForgeLoggedInMutationCommand,
    ForgeLoggedInReadonlyCommand,
)
from forge.webapi.testing.make_request import make_request
from jupiter.framework.auth.auth_token_ext import AuthTokenExt

_SELF = Mock(_global_properties=make_global_properties())
_SIGNED_IN = make_request({"Authorization": "Bearer abc"})


@pytest.mark.parametrize(
    "command", [ForgeGuestMutationCommand, ForgeGuestReadonlyCommand]
)
def test_anybody_can_do_what_is_for_guests(
    command: type[ForgeGuestMutationCommand[Any, Any]],
) -> None:
    """Signed in or not."""
    assert command._build_session(_SELF, make_request({})).auth_token_ext is None
    session = command._build_session(_SELF, _SIGNED_IN)
    assert session.auth_token_ext == AuthTokenExt("abc")
    assert session.component_properties.as_event_source() == "webapi@1.2.3"


@pytest.mark.parametrize(
    "command", [ForgeLoggedInMutationCommand, ForgeLoggedInReadonlyCommand]
)
def test_the_rest_needs_somebody_who_is_signed_in(
    command: type[ForgeLoggedInMutationCommand[Any, Any]],
) -> None:
    """Others are refused before the use case runs."""
    with pytest.raises(HTTPException):
        command._build_session(_SELF, make_request({}))
    session = command._build_session(_SELF, _SIGNED_IN)
    assert session.auth_token_ext == AuthTokenExt("abc")
    assert session.component_properties.as_event_source() == "webapi@1.2.3"
