"""Tests for who a request is from, if that has to be somebody."""

import pytest
from fastapi import HTTPException
from forge.webapi.logged_in_session import logged_in_session
from forge.webapi.testing.make_request import make_request
from jupiter.framework.auth.auth_token_ext import AuthTokenExt


def test_takes_the_token_of_the_request() -> None:
    """Whether it is any good is for the use case to find out."""
    session = logged_in_session(make_request({"Authorization": "Bearer abc"}), "1")
    assert session.auth_token_ext == AuthTokenExt("abc")


def test_refuses_somebody_who_is_not_signed_in() -> None:
    """And says how to be."""
    with pytest.raises(HTTPException) as refused:
        logged_in_session(make_request({}), "1")
    assert refused.value.status_code == 401
    assert refused.value.headers == {"WWW-Authenticate": "Bearer"}
