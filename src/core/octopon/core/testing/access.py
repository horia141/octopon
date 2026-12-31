"""Who may use each use case.

A new use case goes in `ACCESS`. Its test tries each as everybody in `Who`, and fails for one that
is not there. So nobody can forget to say who something is for, or let in more people than they say.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.use_case import UseCase
from jupiter.framework.use_case_io import UseCaseArgsBase
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.health.use_case.health_check import (
    HealthCheckArgs,
    HealthCheckUseCase,
)
from octopon.core.testing.world import DEFAULT_EMAIL_ADDRESS, DEFAULT_PASSWORD
from octopon.core.users.name import UserName
from octopon.core.users.root import UserEmailAlreadyVerifiedError
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.sub.recovery_token.plain import (
    RecoveryTokenPlain,
)
from octopon.core.users.sub.auth_local.use_case.reset_password import (
    InvalidResetPasswordCredentialsError,
    ResetPasswordArgs,
    ResetPasswordUseCase,
)
from octopon.core.users.sub.email_verification.use_case.create import (
    CreateEmailVerificationAttemptArgs,
    CreateEmailVerificationAttemptUseCase,
)
from octopon.core.users.sub.email_verification.use_case.verify import (
    VerifyEmailVerificationAttemptArgs,
    VerifyEmailVerificationAttemptUseCase,
)
from octopon.core.users.sub.email_verification.verification_code_plain import (
    VerificationCodePlain,
)
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.use_case.create import (
    CreateOrganisationArgs,
    CreateOrganisationUseCase,
)
from octopon.core.users.sub.organisation.use_case.find import (
    FindOrganisationsArgs,
    FindOrganisationsUseCase,
)
from octopon.core.users.sub.organisation.use_case.load import (
    LoadOrganisationArgs,
    LoadOrganisationUseCase,
)
from octopon.core.users.use_case.init_create_user_local import (
    InitCreateUserLocalArgs,
    InitCreateUserLocalUseCase,
)
from octopon.core.users.use_case.load_top_level_info import (
    LoadTopLevelInfoArgs,
    LoadTopLevelInfoUseCase,
)
from octopon.core.users.use_case.login_local import LoginLocalArgs, LoginLocalUseCase


class Who(StrEnum):
    """Somebody who tries to use a use case, and what they are in the organisation it is about."""

    GUEST = "guest"
    USER = "user"
    OWNER_OF_ANOTHER = "owner-of-another"
    MEMBER = "member"
    OWNER = "owner"


ANYBODY: Final[frozenset[Who]] = frozenset(Who)
A_USER: Final[frozenset[Who]] = ANYBODY - {Who.GUEST}
A_MEMBER: Final[frozenset[Who]] = frozenset({Who.MEMBER, Who.OWNER})
AN_OWNER: Final[frozenset[Who]] = frozenset({Who.OWNER})


@dataclass(frozen=True)
class Access:
    """Who may use a use case, and how to try it."""

    who: frozenset[Who]
    # What to ask for, given who asks and the organisation to ask it about.
    args: Callable[[Who, EntityId], UseCaseArgsBase]
    # What stops the try once they were let in, for what cannot work for just anybody.
    then: type[Exception] | None = None


_NEW_PASSWORD: Final[PasswordNewPlain] = PasswordNewPlain.from_raw(DEFAULT_PASSWORD)

ACCESS: Final[
    Mapping[type[UseCase[Any, Any, Any, Any, Any, Any, Any]], Access]  # type: ignore[explicit-any]
] = {
    # Health.
    HealthCheckUseCase: Access(ANYBODY, lambda _who, _organisation: HealthCheckArgs()),
    # Accounts.
    InitCreateUserLocalUseCase: Access(
        ANYBODY,
        lambda who, _organisation: InitCreateUserLocalArgs(
            user_email_address=EmailAddress(f"new-{who}@example.com"),
            user_name=UserName("Somebody"),
            user_timezone=Timezone("Europe/London"),
            auth_password=_NEW_PASSWORD,
            auth_password_repeat=_NEW_PASSWORD,
        ),
    ),
    LoadTopLevelInfoUseCase: Access(
        ANYBODY, lambda _who, _organisation: LoadTopLevelInfoArgs()
    ),
    LoginLocalUseCase: Access(
        ANYBODY,
        lambda _who, _organisation: LoginLocalArgs(
            email_address=DEFAULT_EMAIL_ADDRESS,
            password=PasswordPlain(DEFAULT_PASSWORD),
        ),
    ),
    ResetPasswordUseCase: Access(
        ANYBODY,
        lambda _who, _organisation: ResetPasswordArgs(
            email_address=DEFAULT_EMAIL_ADDRESS,
            recovery_token=RecoveryTokenPlain.new_recovery_token(),
            new_password=_NEW_PASSWORD,
            new_password_repeat=_NEW_PASSWORD,
        ),
        then=InvalidResetPasswordCredentialsError,
    ),
    CreateEmailVerificationAttemptUseCase: Access(
        A_USER,
        lambda _who, _organisation: CreateEmailVerificationAttemptArgs(),
        then=UserEmailAlreadyVerifiedError,
    ),
    VerifyEmailVerificationAttemptUseCase: Access(
        A_USER,
        lambda _who, _organisation: VerifyEmailVerificationAttemptArgs(
            code=VerificationCodePlain("123456")
        ),
        then=UserEmailAlreadyVerifiedError,
    ),
    # Organisations.
    CreateOrganisationUseCase: Access(
        A_USER,
        lambda _who, _organisation: CreateOrganisationArgs(
            name=OrganisationName("Another")
        ),
    ),
    FindOrganisationsUseCase: Access(
        A_USER, lambda _who, _organisation: FindOrganisationsArgs()
    ),
    LoadOrganisationUseCase: Access(
        A_MEMBER,
        lambda _who, organisation: LoadOrganisationArgs(
            organisation_ref_id=organisation
        ),
    ),
}
