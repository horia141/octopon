"""Who may use each use case.

A new use case goes in `ACCESS`. Its test tries each as everybody in `Who`, and fails for one that
is not there. So nobody can forget to say who something is for, or let in more people than they say.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.storage.repository import EntityNotFoundError
from jupiter.framework.update_action import UpdateAction
from jupiter.framework.use_case import UseCase
from jupiter.framework.use_case_io import UseCaseArgsBase
from octopon.core.apps.name import AppName
from octopon.core.apps.sub.source.app_source import SourceNotFoundError
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.apps.sub.source.use_case.find_changes import (
    FindAppChangesArgs,
    FindAppChangesUseCase,
)
from octopon.core.apps.sub.source.use_case.find_files import (
    FindAppFilesArgs,
    FindAppFilesUseCase,
)
from octopon.core.apps.sub.source.use_case.load_change import (
    LoadAppChangeArgs,
    LoadAppChangeUseCase,
)
from octopon.core.apps.sub.source.use_case.load_file import (
    LoadAppFileArgs,
    LoadAppFileUseCase,
)
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.use_case.find import (
    FindAppTemplatesArgs,
    FindAppTemplatesUseCase,
)
from octopon.core.apps.use_case.archive import ArchiveAppArgs, ArchiveAppUseCase
from octopon.core.apps.use_case.create import CreateAppArgs, CreateAppUseCase
from octopon.core.apps.use_case.find import FindAppsArgs, FindAppsUseCase
from octopon.core.apps.use_case.finish import FinishAppArgs, FinishAppUseCase
from octopon.core.apps.use_case.load import LoadAppArgs, LoadAppUseCase
from octopon.core.apps.use_case.remove import RemoveAppArgs, RemoveAppUseCase
from octopon.core.apps.use_case.restore import RestoreAppArgs, RestoreAppUseCase
from octopon.core.apps.use_case.update import UpdateAppArgs, UpdateAppUseCase
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.builder.sub.quick_edit.use_case.accept import (
    AcceptQuickEditArgs,
    AcceptQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.answer import (
    AnswerQuickEditArgs,
    AnswerQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.discard import (
    DiscardQuickEditArgs,
    DiscardQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.find import (
    FindQuickEditsArgs,
    FindQuickEditsUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.follow import (
    FollowQuickEditArgs,
    FollowQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.go_on import (
    GoOnWithQuickEditArgs,
    GoOnWithQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.load import (
    LoadQuickEditArgs,
    LoadQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.load_diff import (
    LoadQuickEditDiffArgs,
    LoadQuickEditDiffUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.load_output import (
    LoadQuickEditOutputArgs,
    LoadQuickEditOutputUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.say import (
    SayToQuickEditArgs,
    SayToQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.start import (
    StartQuickEditArgs,
    StartQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.stop import (
    StopQuickEditArgs,
    StopQuickEditUseCase,
)
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.system_url import SystemUrl
from octopon.core.common.timezone import Timezone
from octopon.core.health.use_case.health_check import (
    HealthCheckArgs,
    HealthCheckUseCase,
)
from octopon.core.notifications.testing.builders import an_address
from octopon.core.notifications.use_case.disconnect import (
    DisconnectNotificationsArgs,
    DisconnectNotificationsUseCase,
)
from octopon.core.notifications.use_case.load import (
    LoadNotificationsArgs,
    LoadNotificationsUseCase,
)
from octopon.core.notifications.use_case.reconnect import (
    ReconnectNotificationsArgs,
    ReconnectNotificationsUseCase,
)
from octopon.core.notifications.use_case.send_test import (
    SendTestNotificationArgs,
    SendTestNotificationUseCase,
)
from octopon.core.notifications.use_case.switch_device import (
    SwitchDeviceNotificationsArgs,
    SwitchDeviceNotificationsUseCase,
)
from octopon.core.notifications.use_case.turn_on import (
    TurnOnNotificationsArgs,
    TurnOnNotificationsUseCase,
)
from octopon.core.testing.world import DEFAULT_EMAIL_ADDRESS, DEFAULT_PASSWORD
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.name import UserName
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.root import UserEmailAlreadyVerifiedError
from octopon.core.users.sub.auth_apple.use_case.check_sign_in import (
    CheckAppleSignInArgs,
    CheckAppleSignInUseCase,
)
from octopon.core.users.sub.auth_apple.use_case.link import (
    LinkAppleArgs,
    LinkAppleUseCase,
)
from octopon.core.users.sub.auth_apple.use_case.link_native import (
    LinkAppleNativeArgs,
    LinkAppleNativeUseCase,
)
from octopon.core.users.sub.auth_apple.use_case.start_sign_in import (
    StartAppleSignInArgs,
    StartAppleSignInUseCase,
)
from octopon.core.users.sub.auth_google.use_case.check_sign_in import (
    CheckGoogleSignInArgs,
    CheckGoogleSignInUseCase,
)
from octopon.core.users.sub.auth_google.use_case.link import (
    LinkGoogleArgs,
    LinkGoogleUseCase,
)
from octopon.core.users.sub.auth_google.use_case.link_native import (
    LinkGoogleNativeArgs,
    LinkGoogleNativeUseCase,
)
from octopon.core.users.sub.auth_google.use_case.start_sign_in import (
    StartGoogleSignInArgs,
    StartGoogleSignInUseCase,
)
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.sub.recovery_token.plain import (
    RecoveryTokenPlain,
)
from octopon.core.users.sub.auth_local.use_case.add import (
    AddLocalAuthArgs,
    AddLocalAuthUseCase,
)
from octopon.core.users.sub.auth_local.use_case.change_password import (
    ChangePasswordArgs,
    ChangePasswordUseCase,
)
from octopon.core.users.sub.auth_local.use_case.reset_password import (
    InvalidResetPasswordCredentialsError,
    ResetPasswordArgs,
    ResetPasswordUseCase,
)
from octopon.core.users.sub.device.name import DeviceName
from octopon.core.users.sub.device.testing.builders import (
    A_BROWSER,
    a_browser_registering,
)
from octopon.core.users.sub.device.use_case.find import (
    FindDevicesArgs,
    FindDevicesUseCase,
)
from octopon.core.users.sub.device.use_case.load import (
    LoadDeviceArgs,
    LoadDeviceUseCase,
)
from octopon.core.users.sub.device.use_case.register import RegisterDeviceUseCase
from octopon.core.users.sub.device.use_case.rename import (
    RenameDeviceArgs,
    RenameDeviceUseCase,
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
from octopon.core.users.sub.organisation.sub.invite.summary import InviteSummary
from octopon.core.users.sub.organisation.sub.invite.use_case.accept import (
    AcceptInviteArgs,
    AcceptInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.use_case.create import (
    CreateInviteArgs,
    CreateInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.use_case.find import (
    FindInvitesArgs,
    FindInvitesUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.use_case.load import (
    LoadInviteArgs,
    LoadInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.use_case.open import (
    OpenInviteArgs,
    OpenInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.use_case.revoke import (
    RevokeInviteArgs,
    RevokeInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.use_case.change_role import (
    ChangeMemberRoleArgs,
    ChangeMemberRoleUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.use_case.find import (
    FindMembersArgs,
    FindMembersUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.use_case.leave import (
    LeaveOrganisationArgs,
    LeaveOrganisationUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.use_case.load import (
    LoadMemberArgs,
    LoadMemberUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.use_case.remove import (
    RemoveMemberArgs,
    RemoveMemberUseCase,
)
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
from octopon.core.users.sub.organisation.use_case.update import (
    UpdateOrganisationArgs,
    UpdateOrganisationUseCase,
)
from octopon.core.users.sub.web_ui_settings.color_scheme import ColorScheme
from octopon.core.users.sub.web_ui_settings.use_case.load import (
    LoadWebUiSettingsArgs,
    LoadWebUiSettingsUseCase,
)
from octopon.core.users.sub.web_ui_settings.use_case.update import (
    UpdateWebUiSettingsArgs,
    UpdateWebUiSettingsUseCase,
)
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)
from octopon.core.users.use_case.init_create_user_local import (
    InitCreateUserLocalArgs,
    InitCreateUserLocalUseCase,
)
from octopon.core.users.use_case.init_create_user_or_login_apple import (
    InitCreateUserOrLoginAppleArgs,
    InitCreateUserOrLoginAppleUseCase,
)
from octopon.core.users.use_case.init_create_user_or_login_apple_native import (
    InitCreateUserOrLoginAppleNativeArgs,
    InitCreateUserOrLoginAppleNativeUseCase,
)
from octopon.core.users.use_case.init_create_user_or_login_google import (
    InitCreateUserOrLoginGoogleArgs,
    InitCreateUserOrLoginGoogleUseCase,
)
from octopon.core.users.use_case.init_create_user_or_login_google_native import (
    InitCreateUserOrLoginGoogleNativeArgs,
    InitCreateUserOrLoginGoogleNativeUseCase,
)
from octopon.core.users.use_case.load import LoadUserArgs, LoadUserUseCase
from octopon.core.users.use_case.load_top_level_info import (
    LoadTopLevelInfoArgs,
    LoadTopLevelInfoUseCase,
)
from octopon.core.users.use_case.login_local import LoginLocalArgs, LoginLocalUseCase
from octopon.core.users.use_case.unlink_auth_method import (
    UnlinkAuthMethodArgs,
    UnlinkAuthMethodUseCase,
)
from octopon.core.users.use_case.update import UpdateUserArgs, UpdateUserUseCase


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
class Scene:
    """What there is to ask about: an organisation, and what is in it."""

    organisation: EntityId
    # Somebody in it who tries nothing.
    member: EntityId
    # Somebody in no organisation, who tries nothing either.
    another_user: EntityId
    # One of that user.
    device: EntityId
    # One for an address that nobody has.
    invite: InviteSummary
    app: EntityId
    archived_app: EntityId
    # One with an open quick edit, where the agent is done.
    app_with_quick_edit: EntityId
    quick_edit: EntityId


@dataclass(frozen=True)
class Access:
    """Who may use a use case, and how to try it."""

    who: frozenset[Who]
    # What to ask for, given who asks and what there is to ask about.
    args: Callable[[Who, Scene], UseCaseArgsBase]
    # What stops the try once they were let in, for what cannot work for just anybody.
    then: type[Exception] | None = None


_URL: Final[SystemUrl] = SystemUrl("https://app.example.com")
_NEW_PASSWORD: Final[PasswordNewPlain] = PasswordNewPlain.from_raw(DEFAULT_PASSWORD)

ACCESS: Final[
    Mapping[type[UseCase[Any, Any, Any, Any, Any, Any, Any]], Access]  # type: ignore[explicit-any]
] = {
    # Health.
    HealthCheckUseCase: Access(ANYBODY, lambda _who, _scene: HealthCheckArgs()),
    # Accounts.
    InitCreateUserLocalUseCase: Access(
        ANYBODY,
        lambda who, _scene: InitCreateUserLocalArgs(
            user_email_address=EmailAddress(f"new-{who}@example.com"),
            user_name=UserName("Somebody"),
            user_timezone=Timezone("Europe/London"),
            auth_password=_NEW_PASSWORD,
            auth_password_repeat=_NEW_PASSWORD,
        ),
    ),
    # The instance that these are tried on has neither Google nor Apple.
    StartGoogleSignInUseCase: Access(
        ANYBODY,
        lambda _who, _scene: StartGoogleSignInArgs(
            ready_url=_URL, callback_success_url=_URL, callback_failure_url=_URL
        ),
        then=InputValidationError,
    ),
    CheckGoogleSignInUseCase: Access(
        ANYBODY,
        lambda _who, _scene: CheckGoogleSignInArgs(state="a-state"),
        then=InputValidationError,
    ),
    InitCreateUserOrLoginGoogleUseCase: Access(
        ANYBODY,
        lambda _who, _scene: InitCreateUserOrLoginGoogleArgs(
            code=OauthCode("a-code"),
            ready_url=_URL,
            user_timezone=Timezone("Europe/London"),
        ),
        then=InputValidationError,
    ),
    InitCreateUserOrLoginGoogleNativeUseCase: Access(
        ANYBODY,
        lambda _who, _scene: InitCreateUserOrLoginGoogleNativeArgs(
            code=OauthCode("a-code"),
            user_timezone=Timezone("Europe/London"),
        ),
        then=InputValidationError,
    ),
    StartAppleSignInUseCase: Access(
        ANYBODY,
        lambda _who, _scene: StartAppleSignInArgs(
            ready_url=_URL, callback_success_url=_URL, callback_failure_url=_URL
        ),
        then=InputValidationError,
    ),
    CheckAppleSignInUseCase: Access(
        ANYBODY,
        lambda _who, _scene: CheckAppleSignInArgs(state="a-state"),
        then=InputValidationError,
    ),
    InitCreateUserOrLoginAppleUseCase: Access(
        ANYBODY,
        lambda _who, _scene: InitCreateUserOrLoginAppleArgs(
            code=OauthCode("a-code"),
            ready_url=_URL,
            user_timezone=Timezone("Europe/London"),
            apple_user_json=None,
        ),
        then=InputValidationError,
    ),
    InitCreateUserOrLoginAppleNativeUseCase: Access(
        ANYBODY,
        lambda _who, _scene: InitCreateUserOrLoginAppleNativeArgs(
            code=OauthCode("a-code"),
            user_timezone=Timezone("Europe/London"),
            apple_user_json=None,
        ),
        then=InputValidationError,
    ),
    LoadTopLevelInfoUseCase: Access(
        ANYBODY, lambda _who, _scene: LoadTopLevelInfoArgs()
    ),
    LoginLocalUseCase: Access(
        ANYBODY,
        lambda _who, _scene: LoginLocalArgs(
            email_address=DEFAULT_EMAIL_ADDRESS,
            password=PasswordPlain(DEFAULT_PASSWORD),
        ),
    ),
    ResetPasswordUseCase: Access(
        ANYBODY,
        lambda _who, _scene: ResetPasswordArgs(
            email_address=DEFAULT_EMAIL_ADDRESS,
            recovery_token=RecoveryTokenPlain.new_recovery_token(),
            new_password=_NEW_PASSWORD,
            new_password_repeat=_NEW_PASSWORD,
        ),
        then=InvalidResetPasswordCredentialsError,
    ),
    CreateEmailVerificationAttemptUseCase: Access(
        A_USER,
        lambda _who, _scene: CreateEmailVerificationAttemptArgs(),
        then=UserEmailAlreadyVerifiedError,
    ),
    VerifyEmailVerificationAttemptUseCase: Access(
        A_USER,
        lambda _who, _scene: VerifyEmailVerificationAttemptArgs(
            code=VerificationCodePlain("123456")
        ),
        then=UserEmailAlreadyVerifiedError,
    ),
    LoadUserUseCase: Access(A_USER, lambda _who, _scene: LoadUserArgs()),
    UpdateUserUseCase: Access(
        A_USER,
        lambda _who, _scene: UpdateUserArgs(
            name=UpdateAction.change_to(UserName("Another")),
            timezone=UpdateAction.do_nothing(),
        ),
    ),
    # Everybody here has a password, and nothing else.
    ChangePasswordUseCase: Access(
        A_USER,
        lambda _who, _scene: ChangePasswordArgs(
            current_password=PasswordPlain(DEFAULT_PASSWORD),
            new_password=_NEW_PASSWORD,
            new_password_repeat=_NEW_PASSWORD,
        ),
    ),
    AddLocalAuthUseCase: Access(
        A_USER,
        lambda _who, _scene: AddLocalAuthArgs(
            new_password=_NEW_PASSWORD, new_password_repeat=_NEW_PASSWORD
        ),
        then=InputValidationError,
    ),
    LinkGoogleUseCase: Access(
        A_USER,
        lambda _who, _scene: LinkGoogleArgs(code=OauthCode("a-code"), ready_url=_URL),
        then=InputValidationError,
    ),
    LinkGoogleNativeUseCase: Access(
        A_USER,
        lambda _who, _scene: LinkGoogleNativeArgs(code=OauthCode("a-code")),
        then=InputValidationError,
    ),
    LinkAppleUseCase: Access(
        A_USER,
        lambda _who, _scene: LinkAppleArgs(code=OauthCode("a-code"), ready_url=_URL),
        then=InputValidationError,
    ),
    LinkAppleNativeUseCase: Access(
        A_USER,
        lambda _who, _scene: LinkAppleNativeArgs(code=OauthCode("a-code")),
        then=InputValidationError,
    ),
    UnlinkAuthMethodUseCase: Access(
        A_USER,
        lambda _who, _scene: UnlinkAuthMethodArgs(auth_method=UserAuthMethod.LOCAL),
        then=InputValidationError,
    ),
    CloseAccountUseCase: Access(
        A_USER,
        lambda _who, _scene: CloseAccountArgs(),
        # The only owner, where others are too.
        then=InputValidationError,
    ),
    LoadWebUiSettingsUseCase: Access(
        A_USER, lambda _who, _scene: LoadWebUiSettingsArgs()
    ),
    UpdateWebUiSettingsUseCase: Access(
        A_USER,
        lambda _who, _scene: UpdateWebUiSettingsArgs(
            color_scheme=UpdateAction.change_to(ColorScheme.DARK),
            use_expanded_rail=UpdateAction.do_nothing(),
        ),
    ),
    # Devices. Everybody has their own, and somebody else's is not there for them.
    RegisterDeviceUseCase: Access(A_USER, lambda _who, _scene: a_browser_registering()),
    FindDevicesUseCase: Access(A_USER, lambda _who, _scene: FindDevicesArgs()),
    LoadDeviceUseCase: Access(
        A_USER,
        lambda _who, scene: LoadDeviceArgs(ref_id=scene.device),
        then=EntityNotFoundError,
    ),
    RenameDeviceUseCase: Access(
        A_USER,
        lambda _who, scene: RenameDeviceArgs(
            ref_id=scene.device, name=DeviceName("Another")
        ),
        then=EntityNotFoundError,
    ),
    # The notifications of a user. Nobody here is on a device that has them yet.
    LoadNotificationsUseCase: Access(
        A_USER, lambda _who, _scene: LoadNotificationsArgs()
    ),
    TurnOnNotificationsUseCase: Access(
        A_USER,
        lambda _who, _scene: TurnOnNotificationsArgs(
            device_id=A_BROWSER, push_address=an_address()
        ),
        then=InputValidationError,
    ),
    ReconnectNotificationsUseCase: Access(
        A_USER,
        lambda _who, _scene: ReconnectNotificationsArgs(
            device_id=A_BROWSER, push_address=an_address()
        ),
    ),
    DisconnectNotificationsUseCase: Access(
        A_USER, lambda _who, _scene: DisconnectNotificationsArgs(device_id=A_BROWSER)
    ),
    SwitchDeviceNotificationsUseCase: Access(
        A_USER,
        lambda _who, scene: SwitchDeviceNotificationsArgs(
            device_ref_id=scene.device, is_on=False
        ),
        then=EntityNotFoundError,
    ),
    SendTestNotificationUseCase: Access(
        A_USER,
        lambda _who, scene: SendTestNotificationArgs(device_ref_id=scene.device),
        then=EntityNotFoundError,
    ),
    # Organisations.
    CreateOrganisationUseCase: Access(
        A_USER,
        lambda _who, _scene: CreateOrganisationArgs(name=OrganisationName("Another")),
    ),
    FindOrganisationsUseCase: Access(
        A_USER, lambda _who, _scene: FindOrganisationsArgs()
    ),
    LoadOrganisationUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LoadOrganisationArgs(
            organisation_ref_id=scene.organisation
        ),
    ),
    UpdateOrganisationUseCase: Access(
        AN_OWNER,
        lambda _who, scene: UpdateOrganisationArgs(
            organisation_ref_id=scene.organisation,
            name=UpdateAction.change_to(OrganisationName("Renamed")),
        ),
    ),
    # Members.
    FindMembersUseCase: Access(
        A_MEMBER,
        lambda _who, scene: FindMembersArgs(organisation_ref_id=scene.organisation),
    ),
    LoadMemberUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LoadMemberArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.member
        ),
    ),
    ChangeMemberRoleUseCase: Access(
        AN_OWNER,
        lambda _who, scene: ChangeMemberRoleArgs(
            organisation_ref_id=scene.organisation,
            ref_id=scene.member,
            role=OrganisationRole.MEMBER,
        ),
    ),
    RemoveMemberUseCase: Access(
        AN_OWNER,
        lambda _who, scene: RemoveMemberArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.member
        ),
    ),
    LeaveOrganisationUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LeaveOrganisationArgs(
            organisation_ref_id=scene.organisation
        ),
        # The only owner.
        then=InputValidationError,
    ),
    # Invites.
    CreateInviteUseCase: Access(
        AN_OWNER,
        lambda _who, scene: CreateInviteArgs(
            organisation_ref_id=scene.organisation,
            email_address=EmailAddress("another@example.com"),
            role=OrganisationRole.MEMBER,
            note=None,
        ),
    ),
    FindInvitesUseCase: Access(
        AN_OWNER,
        lambda _who, scene: FindInvitesArgs(organisation_ref_id=scene.organisation),
    ),
    LoadInviteUseCase: Access(
        AN_OWNER,
        lambda _who, scene: LoadInviteArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.invite.ref_id
        ),
    ),
    RevokeInviteUseCase: Access(
        AN_OWNER,
        lambda _who, scene: RevokeInviteArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.invite.ref_id
        ),
    ),
    OpenInviteUseCase: Access(
        ANYBODY,
        lambda _who, scene: OpenInviteArgs(external_id=scene.invite.external_id),
    ),
    AcceptInviteUseCase: Access(
        A_USER,
        lambda _who, scene: AcceptInviteArgs(external_id=scene.invite.external_id),
        # It is for another address than theirs.
        then=InputValidationError,
    ),
    # Apps.
    CreateAppUseCase: Access(
        A_MEMBER,
        lambda _who, scene: CreateAppArgs(
            organisation_ref_id=scene.organisation,
            name=AppName("Another"),
            description=None,
            template=AppTemplateName("empty"),
        ),
    ),
    FindAppFilesUseCase: Access(
        A_MEMBER,
        lambda _who, scene: FindAppFilesArgs(
            organisation_ref_id=scene.organisation,
            app_ref_id=scene.app,
            folder=SourcePath.top(),
        ),
    ),
    LoadAppFileUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LoadAppFileArgs(
            organisation_ref_id=scene.organisation,
            app_ref_id=scene.app,
            path=SourcePath("README.md"),
        ),
    ),
    FindAppChangesUseCase: Access(
        A_MEMBER,
        lambda _who, scene: FindAppChangesArgs(
            organisation_ref_id=scene.organisation, app_ref_id=scene.app, limit=10
        ),
    ),
    LoadAppChangeUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LoadAppChangeArgs(
            organisation_ref_id=scene.organisation,
            app_ref_id=scene.app,
            change_id=SourceChangeId("0" * 40),
        ),
        # There is no such change.
        then=SourceNotFoundError,
    ),
    FindAppTemplatesUseCase: Access(
        A_USER, lambda _who, _scene: FindAppTemplatesArgs()
    ),
    FinishAppUseCase: Access(
        A_MEMBER,
        lambda _who, scene: FinishAppArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.app
        ),
    ),
    FindAppsUseCase: Access(
        A_MEMBER,
        lambda _who, scene: FindAppsArgs(
            organisation_ref_id=scene.organisation, allow_archived=True
        ),
    ),
    LoadAppUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LoadAppArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.app
        ),
    ),
    UpdateAppUseCase: Access(
        A_MEMBER,
        lambda _who, scene: UpdateAppArgs(
            organisation_ref_id=scene.organisation,
            ref_id=scene.app,
            name=UpdateAction.change_to(AppName("Another")),
            description=UpdateAction.do_nothing(),
        ),
    ),
    ArchiveAppUseCase: Access(
        A_MEMBER,
        lambda _who, scene: ArchiveAppArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.app
        ),
    ),
    RestoreAppUseCase: Access(
        A_MEMBER,
        lambda _who, scene: RestoreAppArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.app
        ),
    ),
    RemoveAppUseCase: Access(
        AN_OWNER,
        lambda _who, scene: RemoveAppArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.archived_app
        ),
    ),
    # Quick edits.
    StartQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: StartQuickEditArgs(
            organisation_ref_id=scene.organisation,
            app_ref_id=scene.app_with_quick_edit,
            wish=QuickEditText("Make it blue"),
        ),
        # The app has an open one, which takes a decision first.
        then=InputValidationError,
    ),
    FindQuickEditsUseCase: Access(
        A_MEMBER,
        lambda _who, scene: FindQuickEditsArgs(
            organisation_ref_id=scene.organisation, app_ref_id=scene.app_with_quick_edit
        ),
    ),
    LoadQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LoadQuickEditArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.quick_edit
        ),
    ),
    LoadQuickEditDiffUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LoadQuickEditDiffArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.quick_edit
        ),
    ),
    LoadQuickEditOutputUseCase: Access(
        A_MEMBER,
        lambda _who, scene: LoadQuickEditOutputArgs(
            organisation_ref_id=scene.organisation,
            ref_id=scene.quick_edit,
            event_id=RunEventId(1, 1),
        ),
        # There is nothing that long in it.
        then=InputValidationError,
    ),
    FollowQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: FollowQuickEditArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.quick_edit, after=None
        ),
    ),
    SayToQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: SayToQuickEditArgs(
            organisation_ref_id=scene.organisation,
            ref_id=scene.quick_edit,
            text=QuickEditText("And red"),
        ),
    ),
    AnswerQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: AnswerQuickEditArgs(
            organisation_ref_id=scene.organisation,
            ref_id=scene.quick_edit,
            question_id="1",
            text=QuickEditText("Yes"),
        ),
        # The agent waits for somebody to say something, and asked nothing.
        then=InputValidationError,
    ),
    StopQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: StopQuickEditArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.quick_edit
        ),
        # The agent is not at work.
        then=InputValidationError,
    ),
    GoOnWithQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: GoOnWithQuickEditArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.quick_edit, text=None
        ),
        # It is far from its limit.
        then=InputValidationError,
    ),
    AcceptQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: AcceptQuickEditArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.quick_edit
        ),
        # Nothing changed in it.
        then=InputValidationError,
    ),
    DiscardQuickEditUseCase: Access(
        A_MEMBER,
        lambda _who, scene: DiscardQuickEditArgs(
            organisation_ref_id=scene.organisation, ref_id=scene.quick_edit
        ),
        # It is over once the first one did.
        then=InputValidationError,
    ),
}
