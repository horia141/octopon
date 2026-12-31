"""What the server answers when a use case of ThoughtForge goes wrong."""

from jupiter.framework.appform.webapi.exception import WebApiError
from octopon.core.users.root import (
    UserAlreadyExistsButIsArchivedError,
    UserAlreadyExistsError,
    UserEmailAlreadyVerifiedError,
    UserEmailNotVerifiedError,
    UserNotFoundError,
)
from octopon.core.users.sub.auth_local.use_case.change_password import (
    InvalidChangePasswordCredentialsError,
)
from octopon.core.users.sub.auth_local.use_case.reset_password import (
    InvalidResetPasswordCredentialsError,
)
from octopon.core.users.sub.email_verification.email_sender import EmailSendError
from octopon.core.users.sub.email_verification.root import (
    NoActiveEmailVerificationAttemptError,
    TooManyEmailVerificationAttemptsError,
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


class UserAlreadyExistsButIsArchivedHandler(
    OctoponExceptionHandler[UserAlreadyExistsButIsArchivedError]
):
    """Handle errors of signing up with the address of a closed account."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_422_UNPROCESSABLE_CONTENT

    def get_detail(self, exception: UserAlreadyExistsButIsArchivedError) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "The account with this email address was closed, and it cannot be used again",
            loc=["body"],
            msg="The account with this email address was closed, and it cannot be used again",
            error_type="value_error.useralreadyexistsbutisarchivederror",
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


class InvalidChangePasswordCredentialsHandler(
    OctoponExceptionHandler[InvalidChangePasswordCredentialsError]
):
    """Handle invalid change password credentials errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_422_UNPROCESSABLE_CONTENT

    def get_detail(
        self, exception: InvalidChangePasswordCredentialsError
    ) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "The current password is wrong",
            loc=["body", "current_password"],
            msg="The current password is wrong",
            error_type="value_error.invalidchangepasswordcredentialserror",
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


class UserEmailAlreadyVerifiedHandler(
    OctoponExceptionHandler[UserEmailAlreadyVerifiedError]
):
    """Handle email address already verified errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_422_UNPROCESSABLE_CONTENT

    def get_detail(self, exception: UserEmailAlreadyVerifiedError) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "The email address is verified already",
            loc=["body"],
            msg="The email address is verified already",
            error_type="value_error.useremailalreadyverifiederror",
        )


class UserEmailNotVerifiedHandler(OctoponExceptionHandler[UserEmailNotVerifiedError]):
    """Handle email address not verified errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_403_FORBIDDEN

    def get_detail(self, exception: UserEmailNotVerifiedError) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "The email address has to be verified first",
            loc=["body"],
            msg="The email address has to be verified first",
            error_type="value_error.useremailnotverifiederror",
        )


class NoActiveEmailVerificationAttemptHandler(
    OctoponExceptionHandler[NoActiveEmailVerificationAttemptError]
):
    """Handle no active email verification attempt errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_422_UNPROCESSABLE_CONTENT

    def get_detail(
        self, exception: NoActiveEmailVerificationAttemptError
    ) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "There is no code that still works. Please ask for a new one.",
            loc=["body"],
            msg="There is no code that still works. Please ask for a new one.",
            error_type="value_error.noactiveemailverificationattempterror",
        )


class TooManyEmailVerificationAttemptsHandler(
    OctoponExceptionHandler[TooManyEmailVerificationAttemptsError]
):
    """Handle too many email verification attempts errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_429_TOO_MANY_REQUESTS

    def get_detail(
        self, exception: TooManyEmailVerificationAttemptsError
    ) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "You asked for too many codes. Please try again in an hour.",
            loc=["body"],
            msg="You asked for too many codes. Please try again in an hour.",
            error_type="value_error.toomanyemailverificationattemptserror",
        )


class EmailSendErrorHandler(OctoponExceptionHandler[EmailSendError]):
    """Handle email send errors."""

    @staticmethod
    def get_status_code() -> int:
        """Get the status code for the exception."""
        return status.HTTP_502_BAD_GATEWAY

    def get_detail(self, exception: EmailSendError) -> WebApiError:
        """Get the detail for the exception."""
        return WebApiError.validation(
            "We could not send the email. Please try again.",
            loc=["body"],
            msg="We could not send the email. Please try again.",
            error_type="value_error.emailsenderror",
        )
