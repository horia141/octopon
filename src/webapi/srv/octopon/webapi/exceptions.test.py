"""Tests for what the server answers when a use case goes wrong.

Each handler is attached to a bare app, as the server attaches it, with a route that raises the
error that it handles.
"""

import inspect
from typing import Any
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from jupiter.framework.appform.appform import handled_exception_type
from octopon.core.testing.config import make_global_properties
from octopon.webapi import exceptions
from octopon.webapi.config import OctoponExceptionHandler
from octopon.webapi.exceptions import (
    EmailSendErrorHandler,
    InvalidChangePasswordCredentialsHandler,
    InvalidLoginCredentialsHandler,
    InvalidResetPasswordCredentialsHandler,
    NoActiveEmailVerificationAttemptHandler,
    TooManyEmailVerificationAttemptsHandler,
    UserAlreadyExistsButIsArchivedHandler,
    UserAlreadyExistsHandler,
    UserEmailAlreadyVerifiedHandler,
    UserEmailNotVerifiedHandler,
    UserNotFoundHandler,
)

_ANSWERS: dict[type[OctoponExceptionHandler[Any]], tuple[int, str]] = {
    UserAlreadyExistsHandler: (
        422,
        "Somebody has an account with this email address already",
    ),
    UserAlreadyExistsButIsArchivedHandler: (
        422,
        "The account with this email address was closed, and it cannot be used again",
    ),
    InvalidLoginCredentialsHandler: (422, "The email address or the password is wrong"),
    InvalidChangePasswordCredentialsHandler: (422, "The current password is wrong"),
    InvalidResetPasswordCredentialsHandler: (
        422,
        "The email address or the recovery token is wrong",
    ),
    UserNotFoundHandler: (410, "User does not exist"),
    UserEmailAlreadyVerifiedHandler: (422, "The email address is verified already"),
    UserEmailNotVerifiedHandler: (403, "The email address has to be verified first"),
    NoActiveEmailVerificationAttemptHandler: (
        422,
        "There is no code that still works. Please ask for a new one.",
    ),
    TooManyEmailVerificationAttemptsHandler: (
        429,
        "You asked for too many codes. Please try again in an hour.",
    ),
    EmailSendErrorHandler: (502, "We could not send the email. Please try again."),
}


@pytest.mark.parametrize("handler", _ANSWERS, ids=lambda it: it.__name__)
def test_says_what_went_wrong_and_nothing_that_the_error_knew(
    handler: type[OctoponExceptionHandler[Any]],
) -> None:
    """For a person, and with a type for a program."""
    exception_type = handled_exception_type(handler)
    app = FastAPI()
    handler(make_global_properties(), Mock(), exception_type).attach_handler(app)

    @app.get("/")
    def fail() -> None:
        raise exception_type("what the error knew")

    response = TestClient(app).get("/")

    status, message = _ANSWERS[handler]
    assert response.status_code == status
    [detail] = response.json()["detail"]
    assert detail["msg"] == message
    assert detail["type"] == f"value_error.{exception_type.__name__.lower()}"
    assert "what the error knew" not in response.text


def test_every_handler_is_tested_here() -> None:
    """A new one needs its answer above."""
    handlers = {
        it
        for _, it in inspect.getmembers(exceptions, inspect.isclass)
        if it.__module__ == exceptions.__name__
    }
    assert handlers == set(_ANSWERS)
