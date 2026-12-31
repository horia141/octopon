"""What the server answers when a use case of ThoughtForge goes wrong."""

from jupiter.framework.appform.webapi.exception import WebApiError
from octopon.core.users.root import UserAlreadyExistsError, UserNotFoundError
from octopon.core.users.sub.auth_local.use_case.reset_password import (
    InvalidResetPasswordCredentialsError,
)
from octopon.core.users.use_case.login_local import InvalidLoginCredentialsError
from octopon.webapi.config import OctoponExceptionHandler
from starlette import status


class UserAlreadyExistsHandler(OctoponExceptionHandler[UserAlreadyExistsError]):
    """Handle user already exists errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_422_UNPROCESSABLE_CONTENT

    def get_detail(self, exception: UserAlreadyExistsError) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "Somebody has an account with this email address already",
            loc=["body"],
            msg="Somebody has an account with this email address already",
            error_type="value_error.useralreadyexistserror",
        )


class InvalidLoginCredentialsHandler(
    OctoponExceptionHandler[InvalidLoginCredentialsError]
):
    """Handle invalid login credentials errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_422_UNPROCESSABLE_CONTENT

    def get_detail(self, exception: InvalidLoginCredentialsError) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "The email address or the password is wrong",
            loc=["body"],
            msg="The email address or the password is wrong",
            error_type="value_error.invalidlogincredentialserror",
        )


class InvalidResetPasswordCredentialsHandler(
    OctoponExceptionHandler[InvalidResetPasswordCredentialsError]
):
    """Handle invalid reset password credentials errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_422_UNPROCESSABLE_CONTENT

    def get_detail(
        self, exception: InvalidResetPasswordCredentialsError
    ) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "The email address or the recovery token is wrong",
            loc=["body"],
            msg="The email address or the recovery token is wrong",
            error_type="value_error.invalidresetpasswordcredentialserror",
        )


class UserNotFoundHandler(OctoponExceptionHandler[UserNotFoundError]):
    """Handle user not found errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_410_GONE

    def get_detail(self, exception: UserNotFoundError) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "User does not exist",
            loc=["body"],
            msg="User does not exist",
            error_type="value_error.usernotfounderror",
        )
