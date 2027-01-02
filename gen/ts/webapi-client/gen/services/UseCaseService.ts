/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AcceptInviteArgs } from '../models/AcceptInviteArgs';
import type { AcceptInviteResult } from '../models/AcceptInviteResult';
import type { AcceptQuickEditArgs } from '../models/AcceptQuickEditArgs';
import type { AcceptQuickEditResult } from '../models/AcceptQuickEditResult';
import type { AddLocalAuthArgs } from '../models/AddLocalAuthArgs';
import type { AddLocalAuthResult } from '../models/AddLocalAuthResult';
import type { AnswerQuickEditArgs } from '../models/AnswerQuickEditArgs';
import type { ArchiveAppArgs } from '../models/ArchiveAppArgs';
import type { ChangeMemberRoleArgs } from '../models/ChangeMemberRoleArgs';
import type { ChangePasswordArgs } from '../models/ChangePasswordArgs';
import type { CheckAppleSignInArgs } from '../models/CheckAppleSignInArgs';
import type { CheckAppleSignInResult } from '../models/CheckAppleSignInResult';
import type { CheckGoogleSignInArgs } from '../models/CheckGoogleSignInArgs';
import type { CheckGoogleSignInResult } from '../models/CheckGoogleSignInResult';
import type { CloseAccountArgs } from '../models/CloseAccountArgs';
import type { CreateAppArgs } from '../models/CreateAppArgs';
import type { CreateAppResult } from '../models/CreateAppResult';
import type { CreateEmailVerificationAttemptArgs } from '../models/CreateEmailVerificationAttemptArgs';
import type { CreateInviteArgs } from '../models/CreateInviteArgs';
import type { CreateInviteResult } from '../models/CreateInviteResult';
import type { CreateOrganisationArgs } from '../models/CreateOrganisationArgs';
import type { CreateOrganisationResult } from '../models/CreateOrganisationResult';
import type { DiscardQuickEditArgs } from '../models/DiscardQuickEditArgs';
import type { DisconnectNotificationsArgs } from '../models/DisconnectNotificationsArgs';
import type { FindAppChangesArgs } from '../models/FindAppChangesArgs';
import type { FindAppChangesResult } from '../models/FindAppChangesResult';
import type { FindAppFilesArgs } from '../models/FindAppFilesArgs';
import type { FindAppFilesResult } from '../models/FindAppFilesResult';
import type { FindAppsArgs } from '../models/FindAppsArgs';
import type { FindAppsResult } from '../models/FindAppsResult';
import type { FindAppTemplatesArgs } from '../models/FindAppTemplatesArgs';
import type { FindAppTemplatesResult } from '../models/FindAppTemplatesResult';
import type { FindDevicesArgs } from '../models/FindDevicesArgs';
import type { FindDevicesResult } from '../models/FindDevicesResult';
import type { FindInvitesArgs } from '../models/FindInvitesArgs';
import type { FindInvitesResult } from '../models/FindInvitesResult';
import type { FindMembersArgs } from '../models/FindMembersArgs';
import type { FindMembersResult } from '../models/FindMembersResult';
import type { FindOrganisationsArgs } from '../models/FindOrganisationsArgs';
import type { FindOrganisationsResult } from '../models/FindOrganisationsResult';
import type { FindQuickEditsArgs } from '../models/FindQuickEditsArgs';
import type { FindQuickEditsResult } from '../models/FindQuickEditsResult';
import type { FinishAppArgs } from '../models/FinishAppArgs';
import type { FollowQuickEditArgs } from '../models/FollowQuickEditArgs';
import type { FollowQuickEditResult } from '../models/FollowQuickEditResult';
import type { GoOnWithQuickEditArgs } from '../models/GoOnWithQuickEditArgs';
import type { InitCreateUserLocalArgs } from '../models/InitCreateUserLocalArgs';
import type { InitCreateUserLocalResult } from '../models/InitCreateUserLocalResult';
import type { InitCreateUserOrLoginAppleArgs } from '../models/InitCreateUserOrLoginAppleArgs';
import type { InitCreateUserOrLoginAppleNativeArgs } from '../models/InitCreateUserOrLoginAppleNativeArgs';
import type { InitCreateUserOrLoginAppleResult } from '../models/InitCreateUserOrLoginAppleResult';
import type { InitCreateUserOrLoginGoogleArgs } from '../models/InitCreateUserOrLoginGoogleArgs';
import type { InitCreateUserOrLoginGoogleNativeArgs } from '../models/InitCreateUserOrLoginGoogleNativeArgs';
import type { InitCreateUserOrLoginGoogleResult } from '../models/InitCreateUserOrLoginGoogleResult';
import type { LeaveOrganisationArgs } from '../models/LeaveOrganisationArgs';
import type { LinkAppleArgs } from '../models/LinkAppleArgs';
import type { LinkAppleNativeArgs } from '../models/LinkAppleNativeArgs';
import type { LinkGoogleArgs } from '../models/LinkGoogleArgs';
import type { LinkGoogleNativeArgs } from '../models/LinkGoogleNativeArgs';
import type { LoadAppArgs } from '../models/LoadAppArgs';
import type { LoadAppChangeArgs } from '../models/LoadAppChangeArgs';
import type { LoadAppChangeResult } from '../models/LoadAppChangeResult';
import type { LoadAppFileArgs } from '../models/LoadAppFileArgs';
import type { LoadAppFileResult } from '../models/LoadAppFileResult';
import type { LoadAppResult } from '../models/LoadAppResult';
import type { LoadDeviceArgs } from '../models/LoadDeviceArgs';
import type { LoadDeviceResult } from '../models/LoadDeviceResult';
import type { LoadInviteArgs } from '../models/LoadInviteArgs';
import type { LoadInviteResult } from '../models/LoadInviteResult';
import type { LoadMemberArgs } from '../models/LoadMemberArgs';
import type { LoadMemberResult } from '../models/LoadMemberResult';
import type { LoadNotificationsArgs } from '../models/LoadNotificationsArgs';
import type { LoadNotificationsResult } from '../models/LoadNotificationsResult';
import type { LoadOrganisationArgs } from '../models/LoadOrganisationArgs';
import type { LoadOrganisationResult } from '../models/LoadOrganisationResult';
import type { LoadQuickEditArgs } from '../models/LoadQuickEditArgs';
import type { LoadQuickEditDiffArgs } from '../models/LoadQuickEditDiffArgs';
import type { LoadQuickEditDiffResult } from '../models/LoadQuickEditDiffResult';
import type { LoadQuickEditOutputArgs } from '../models/LoadQuickEditOutputArgs';
import type { LoadQuickEditOutputResult } from '../models/LoadQuickEditOutputResult';
import type { LoadQuickEditResult } from '../models/LoadQuickEditResult';
import type { LoadTopLevelInfoArgs } from '../models/LoadTopLevelInfoArgs';
import type { LoadTopLevelInfoResult } from '../models/LoadTopLevelInfoResult';
import type { LoadUserArgs } from '../models/LoadUserArgs';
import type { LoadUserResult } from '../models/LoadUserResult';
import type { LoadWebUiSettingsArgs } from '../models/LoadWebUiSettingsArgs';
import type { LoadWebUiSettingsResult } from '../models/LoadWebUiSettingsResult';
import type { LoginLocalArgs } from '../models/LoginLocalArgs';
import type { LoginLocalResult } from '../models/LoginLocalResult';
import type { OpenInviteArgs } from '../models/OpenInviteArgs';
import type { OpenInviteResult } from '../models/OpenInviteResult';
import type { ReconnectNotificationsArgs } from '../models/ReconnectNotificationsArgs';
import type { RegisterDeviceArgs } from '../models/RegisterDeviceArgs';
import type { RegisterDeviceResult } from '../models/RegisterDeviceResult';
import type { RemoveAppArgs } from '../models/RemoveAppArgs';
import type { RemoveMemberArgs } from '../models/RemoveMemberArgs';
import type { RenameDeviceArgs } from '../models/RenameDeviceArgs';
import type { ResetPasswordArgs } from '../models/ResetPasswordArgs';
import type { ResetPasswordResult } from '../models/ResetPasswordResult';
import type { RestoreAppArgs } from '../models/RestoreAppArgs';
import type { RevokeInviteArgs } from '../models/RevokeInviteArgs';
import type { RunStartedResult } from '../models/RunStartedResult';
import type { SayToQuickEditArgs } from '../models/SayToQuickEditArgs';
import type { SendTestNotificationArgs } from '../models/SendTestNotificationArgs';
import type { SendTestNotificationResult } from '../models/SendTestNotificationResult';
import type { StartAppleSignInArgs } from '../models/StartAppleSignInArgs';
import type { StartAppleSignInResult } from '../models/StartAppleSignInResult';
import type { StartGoogleSignInArgs } from '../models/StartGoogleSignInArgs';
import type { StartGoogleSignInResult } from '../models/StartGoogleSignInResult';
import type { StartQuickEditArgs } from '../models/StartQuickEditArgs';
import type { StopQuickEditArgs } from '../models/StopQuickEditArgs';
import type { SwitchDeviceNotificationsArgs } from '../models/SwitchDeviceNotificationsArgs';
import type { TurnOnNotificationsArgs } from '../models/TurnOnNotificationsArgs';
import type { UnlinkAuthMethodArgs } from '../models/UnlinkAuthMethodArgs';
import type { UpdateAppArgs } from '../models/UpdateAppArgs';
import type { UpdateOrganisationArgs } from '../models/UpdateOrganisationArgs';
import type { UpdateUserArgs } from '../models/UpdateUserArgs';
import type { UpdateWebUiSettingsArgs } from '../models/UpdateWebUiSettingsArgs';
import type { VerifyEmailVerificationAttemptArgs } from '../models/VerifyEmailVerificationAttemptArgs';
import type { VerifyEmailVerificationAttemptResult } from '../models/VerifyEmailVerificationAttemptResult';
import type { CancelablePromise } from '../core/CancelablePromise';
import type { BaseHttpRequest } from '../core/BaseHttpRequest';
export class UseCaseService {
    constructor(public readonly httpRequest: BaseHttpRequest) {}
    /**
     * Find the latest changes to an app, archived or not.
     * @param requestBody The input data
     * @returns FindAppChangesResult Successful response
     * @throws ApiError
     */
    public findAppChanges(
        requestBody?: FindAppChangesArgs,
    ): CancelablePromise<FindAppChangesResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-app-changes',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find the folders and files in a folder of an app, archived or not.
     * @param requestBody The input data
     * @returns FindAppFilesResult Successful response
     * @throws ApiError
     */
    public findAppFiles(
        requestBody?: FindAppFilesArgs,
    ): CancelablePromise<FindAppFilesResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-app-files',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load a change to an app, archived or not, with what it did to each file.
     * @param requestBody The input data
     * @returns LoadAppChangeResult Successful response
     * @throws ApiError
     */
    public loadAppChange(
        requestBody?: LoadAppChangeArgs,
    ): CancelablePromise<LoadAppChangeResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-app-change',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load a file of an app, archived or not, as it is now.
     * @param requestBody The input data
     * @returns LoadAppFileResult Successful response
     * @throws ApiError
     */
    public loadAppFile(
        requestBody?: LoadAppFileArgs,
    ): CancelablePromise<LoadAppFileResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-app-file',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find the templates that an app can be made from.
     * @param requestBody The input data
     * @returns FindAppTemplatesResult Successful response
     * @throws ApiError
     */
    public findAppTemplates(
        requestBody?: FindAppTemplatesArgs,
    ): CancelablePromise<FindAppTemplatesResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-app-templates',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Put an app out of the way. It loses nothing, and can be restored.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public archiveApp(
        requestBody?: ArchiveAppArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/archive-app',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Create an app, which all the members of the organisation can then work on.
     * @param requestBody The input data
     * @returns CreateAppResult Successful response
     * @throws ApiError
     */
    public createApp(
        requestBody?: CreateAppArgs,
    ): CancelablePromise<CreateAppResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/create-app',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find the apps of an organisation.
     * @param requestBody The input data
     * @returns FindAppsResult Successful response
     * @throws ApiError
     */
    public findApps(
        requestBody?: FindAppsArgs,
    ): CancelablePromise<FindAppsResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-apps',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Try again to make the source of an app, if it is not ready.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public finishApp(
        requestBody?: FinishAppArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/finish-app',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load an app, archived or not.
     * @param requestBody The input data
     * @returns LoadAppResult Successful response
     * @throws ApiError
     */
    public loadApp(
        requestBody?: LoadAppArgs,
    ): CancelablePromise<LoadAppResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-app',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Delete an archived app and its source, for good.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public removeApp(
        requestBody?: RemoveAppArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/remove-app',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Bring an app back from the archive, as it was.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public restoreApp(
        requestBody?: RestoreAppArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/restore-app',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Change the name or the description of an app.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public updateApp(
        requestBody?: UpdateAppArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/update-app',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Make a quick edit one change of its app, after which it is over.
     * @param requestBody The input data
     * @returns AcceptQuickEditResult Successful response
     * @throws ApiError
     */
    public acceptQuickEdit(
        requestBody?: AcceptQuickEditArgs,
    ): CancelablePromise<AcceptQuickEditResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/accept-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Answer what the agent asked.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public answerQuickEdit(
        requestBody?: AnswerQuickEditArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/answer-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Delete the files of a quick edit, after which it is over. What was said in it stays.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public discardQuickEdit(
        requestBody?: DiscardQuickEditArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/discard-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find the quick edits of an app, archived or not.
     * @param requestBody The input data
     * @returns FindQuickEditsResult Successful response
     * @throws ApiError
     */
    public findQuickEdits(
        requestBody?: FindQuickEditsArgs,
    ): CancelablePromise<FindQuickEditsResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-quick-edits',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Follow what is said and done in a quick edit, for a minute or until it is over.
     * @param requestBody The input data
     * @returns FollowQuickEditResult Successful response
     * @throws ApiError
     */
    public followQuickEdit(
        requestBody?: FollowQuickEditArgs,
    ): CancelablePromise<FollowQuickEditResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/follow-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Let a quick edit that reached its limit cost as much again.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public goOnWithQuickEdit(
        requestBody?: GoOnWithQuickEditArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/go-on-with-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load how far a quick edit is. What is said in it comes from following it.
     * @param requestBody The input data
     * @returns LoadQuickEditResult Successful response
     * @throws ApiError
     */
    public loadQuickEdit(
        requestBody?: LoadQuickEditArgs,
    ): CancelablePromise<LoadQuickEditResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load what is different from the app, as far as the agent finished.
     * @param requestBody The input data
     * @returns LoadQuickEditDiffResult Successful response
     * @throws ApiError
     */
    public loadQuickEditDiff(
        requestBody?: LoadQuickEditDiffArgs,
    ): CancelablePromise<LoadQuickEditDiffResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-quick-edit-diff',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load all of something long, of which the conversation has only the start.
     * @param requestBody The input data
     * @returns LoadQuickEditOutputResult Successful response
     * @throws ApiError
     */
    public loadQuickEditOutput(
        requestBody?: LoadQuickEditOutputArgs,
    ): CancelablePromise<LoadQuickEditOutputResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-quick-edit-output',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Tell the agent something, while it works or to have it go on.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public sayToQuickEdit(
        requestBody?: SayToQuickEditArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/say-to-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Have an agent change an app, which goes on until a member accepts or discards it.
     * @param requestBody The input data
     * @returns RunStartedResult Successful response
     * @throws ApiError
     */
    public startQuickEdit(
        requestBody?: StartQuickEditArgs,
    ): CancelablePromise<RunStartedResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/start-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Stop the agent, which loses nothing of what it did. It can be told how to go on.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public stopQuickEdit(
        requestBody?: StopQuickEditArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/stop-quick-edit',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Stop sending anything to the device that the user is on.
     *
     * For when they sign out. It stays on, for when they are back.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public disconnectNotifications(
        requestBody?: DisconnectNotificationsArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/disconnect-notifications',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load which devices of the user get notifications, and how to turn them on.
     * @param requestBody The input data
     * @returns LoadNotificationsResult Successful response
     * @throws ApiError
     */
    public loadNotifications(
        requestBody?: LoadNotificationsArgs,
    ): CancelablePromise<LoadNotificationsResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-notifications',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Note where the device that the user is on gets its pushes now.
     *
     * The page asks for this by itself, after the user signs in again or when the push
     * service moved the device. So it turns nothing on: for a device the user never turned
     * notifications on for, it only ends those of whoever was there before.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public reconnectNotifications(
        requestBody?: ReconnectNotificationsArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/reconnect-notifications',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Send a test notification to a device, to see that it gets there.
     * @param requestBody The input data
     * @returns SendTestNotificationResult Successful response
     * @throws ApiError
     */
    public sendTestNotification(
        requestBody?: SendTestNotificationArgs,
    ): CancelablePromise<SendTestNotificationResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/send-test-notification',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Switch the notifications of any device of the user on or off.
     *
     * The first time they have to be turned on from the device itself, as it has to say
     * where to send them.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public switchDeviceNotifications(
        requestBody?: SwitchDeviceNotificationsArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/switch-device-notifications',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Turn notifications on for the device that the user is on.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public turnOnNotifications(
        requestBody?: TurnOnNotificationsArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/turn-on-notifications',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find out where somebody goes who comes back from Apple.
     *
     * Their code goes there too. So it fails if the state is not one that we gave.
     *
     * @param requestBody The input data
     * @returns CheckAppleSignInResult Successful response
     * @throws ApiError
     */
    public checkAppleSignIn(
        requestBody?: CheckAppleSignInArgs,
    ): CancelablePromise<CheckAppleSignInResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/check-apple-sign-in',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Let whoever asks also sign in with the account at Apple that they just showed is theirs.
     *
     * Its address can be another one than theirs here. Nothing else about them changes.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public linkApple(
        requestBody?: LinkAppleArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/link-apple',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Let whoever asks also sign in with the account at Apple that their phone has.
     *
     * They never left the mobile app, so unlike in a browser there is no address that they came back
     * to.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public linkAppleNative(
        requestBody?: LinkAppleNativeArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/link-apple-native',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find out which page of Apple to go to, to sign in.
     * @param requestBody The input data
     * @returns StartAppleSignInResult Successful response
     * @throws ApiError
     */
    public startAppleSignIn(
        requestBody?: StartAppleSignInArgs,
    ): CancelablePromise<StartAppleSignInResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/start-apple-sign-in',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find out where somebody goes who comes back from Google.
     *
     * Their code goes there too. So it fails if the state is not one that we gave.
     *
     * @param requestBody The input data
     * @returns CheckGoogleSignInResult Successful response
     * @throws ApiError
     */
    public checkGoogleSignIn(
        requestBody?: CheckGoogleSignInArgs,
    ): CancelablePromise<CheckGoogleSignInResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/check-google-sign-in',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Let whoever asks also sign in with the account at Google that they just showed is theirs.
     *
     * Its address can be another one than theirs here. Nothing else about them changes.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public linkGoogle(
        requestBody?: LinkGoogleArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/link-google',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Let whoever asks also sign in with the account at Google that their phone has.
     *
     * They never left the mobile app, so unlike in a browser there is no address that they came back
     * to.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public linkGoogleNative(
        requestBody?: LinkGoogleNativeArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/link-google-native',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find out which page of Google to go to, to sign in.
     * @param requestBody The input data
     * @returns StartGoogleSignInResult Successful response
     * @throws ApiError
     */
    public startGoogleSignIn(
        requestBody?: StartGoogleSignInArgs,
    ): CancelablePromise<StartGoogleSignInResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/start-google-sign-in',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Let whoever asks also sign in with their address and a password.
     *
     * The address is theirs for sure, as nobody can do anything here before it is verified.
     *
     * @param requestBody The input data
     * @returns AddLocalAuthResult Successful response
     * @throws ApiError
     */
    public addLocalAuth(
        requestBody?: AddLocalAuthArgs,
    ): CancelablePromise<AddLocalAuthResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/add-local-auth',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Change the password of whoever asks, who has to know the one they have.
     *
     * Their recovery token stays the same.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public changePassword(
        requestBody?: ChangePasswordArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/change-password',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Replace a forgotten password, for whoever has the recovery token.
     *
     * The token is used up, and they get a new one.
     *
     * @param requestBody The input data
     * @returns ResetPasswordResult Successful response
     * @throws ApiError
     */
    public resetPassword(
        requestBody?: ResetPasswordArgs,
    ): CancelablePromise<ResetPasswordResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/reset-password',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find the devices that the user uses ThoughtForge on.
     * @param requestBody The input data
     * @returns FindDevicesResult Successful response
     * @throws ApiError
     */
    public findDevices(
        requestBody?: FindDevicesArgs,
    ): CancelablePromise<FindDevicesResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-devices',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load a device of the user.
     * @param requestBody The input data
     * @returns LoadDeviceResult Successful response
     * @throws ApiError
     */
    public loadDevice(
        requestBody?: LoadDeviceArgs,
    ): CancelablePromise<LoadDeviceResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-device',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Note that the user is on a device today, be it new or seen before.
     * @param requestBody The input data
     * @returns RegisterDeviceResult Successful response
     * @throws ApiError
     */
    public registerDevice(
        requestBody?: RegisterDeviceArgs,
    ): CancelablePromise<RegisterDeviceResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/register-device',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Give a device of the user a name that they picked.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public renameDevice(
        requestBody?: RenameDeviceArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/rename-device',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Use case for creating an email verification attempt.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public createEmailVerificationAttempt(
        requestBody?: CreateEmailVerificationAttemptArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/create-email-verification-attempt',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Use case for verifying an email verification attempt.
     * @param requestBody The input data
     * @returns VerifyEmailVerificationAttemptResult Successful response
     * @throws ApiError
     */
    public verifyEmailVerificationAttempt(
        requestBody?: VerifyEmailVerificationAttemptArgs,
    ): CancelablePromise<VerifyEmailVerificationAttemptResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/verify-email-verification-attempt',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Join an organisation with an invite, which has to be for the address of the account.
     *
     * Like all that needs somebody to be signed in, it only works once they
     * verified that address, where that is asked of them.
     *
     * @param requestBody The input data
     * @returns AcceptInviteResult Successful response
     * @throws ApiError
     */
    public acceptInvite(
        requestBody?: AcceptInviteArgs,
    ): CancelablePromise<AcceptInviteResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/accept-invite',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Invite somebody to an organisation.
     *
     * Only an account with this email address can use the invite. We do not send
     * it: whoever makes it sends the link.
     *
     * @param requestBody The input data
     * @returns CreateInviteResult Successful response
     * @throws ApiError
     */
    public createInvite(
        requestBody?: CreateInviteArgs,
    ): CancelablePromise<CreateInviteResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/create-invite',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find all the invites to an organisation, whoever made them and whatever became of them.
     * @param requestBody The input data
     * @returns FindInvitesResult Successful response
     * @throws ApiError
     */
    public findInvites(
        requestBody?: FindInvitesArgs,
    ): CancelablePromise<FindInvitesResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-invites',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load an invite to an organisation, for its owners. Whoever got it opens it instead.
     * @param requestBody The input data
     * @returns LoadInviteResult Successful response
     * @throws ApiError
     */
    public loadInvite(
        requestBody?: LoadInviteArgs,
    ): CancelablePromise<LoadInviteResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-invite',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Open the link of an invite, to see who invites to what.
     *
     * Whoever got it may have no account yet, so having the link is enough.
     *
     * @param requestBody The input data
     * @returns OpenInviteResult Successful response
     * @throws ApiError
     */
    public openInvite(
        requestBody?: OpenInviteArgs,
    ): CancelablePromise<OpenInviteResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/open-invite',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Take back an invite that nobody used yet. Its link stops working.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public revokeInvite(
        requestBody?: RevokeInviteArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/revoke-invite',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Change what a member may do. An owner can do it to themselves too.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public changeMemberRole(
        requestBody?: ChangeMemberRoleArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/change-member-role',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find who is in an organisation, and with which role.
     * @param requestBody The input data
     * @returns FindMembersResult Successful response
     * @throws ApiError
     */
    public findMembers(
        requestBody?: FindMembersArgs,
    ): CancelablePromise<FindMembersResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-members',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Leave an organisation. Whoever is its only owner cannot.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public leaveOrganisation(
        requestBody?: LeaveOrganisationArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/leave-organisation',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load a member of an organisation.
     * @param requestBody The input data
     * @returns LoadMemberResult Successful response
     * @throws ApiError
     */
    public loadMember(
        requestBody?: LoadMemberArgs,
    ): CancelablePromise<LoadMemberResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-member',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Remove somebody from an organisation. They keep their account, and can be invited again.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public removeMember(
        requestBody?: RemoveMemberArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/remove-member',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Create an organisation, which whoever creates it is then the owner of.
     * @param requestBody The input data
     * @returns CreateOrganisationResult Successful response
     * @throws ApiError
     */
    public createOrganisation(
        requestBody?: CreateOrganisationArgs,
    ): CancelablePromise<CreateOrganisationResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/create-organisation',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find the organisations that whoever asks is in.
     * @param requestBody The input data
     * @returns FindOrganisationsResult Successful response
     * @throws ApiError
     */
    public findOrganisations(
        requestBody?: FindOrganisationsArgs,
    ): CancelablePromise<FindOrganisationsResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/find-organisations',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Load an organisation, and what whoever asks may do there.
     * @param requestBody The input data
     * @returns LoadOrganisationResult Successful response
     * @throws ApiError
     */
    public loadOrganisation(
        requestBody?: LoadOrganisationArgs,
    ): CancelablePromise<LoadOrganisationResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-organisation',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Change the properties of an organisation.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public updateOrganisation(
        requestBody?: UpdateOrganisationArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/update-organisation',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find out how ThoughtForge looks for whoever asks.
     * @param requestBody The input data
     * @returns LoadWebUiSettingsResult Successful response
     * @throws ApiError
     */
    public loadWebUiSettings(
        requestBody?: LoadWebUiSettingsArgs,
    ): CancelablePromise<LoadWebUiSettingsResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-web-ui-settings',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Change how ThoughtForge looks for whoever asks.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public updateWebUiSettings(
        requestBody?: UpdateWebUiSettingsArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/update-web-ui-settings',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Close the account of whoever asks, with the organisations where nobody else is.
     *
     * There is no way back, and nobody can sign up with the address again.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public closeAccount(
        requestBody?: CloseAccountArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/close-account',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Sign somebody up with an email address and a password.
     *
     * They are signed in from then on, and are in no organisation. Where the
     * instance verifies email addresses, they get a code to enter first.
     *
     * @param requestBody The input data
     * @returns InitCreateUserLocalResult Successful response
     * @throws ApiError
     */
    public initCreateUserLocal(
        requestBody?: InitCreateUserLocalArgs,
    ): CancelablePromise<InitCreateUserLocalResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/init-create-user-local',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Sign somebody in who said yes at Apple, and up if it is their first time.
     *
     * Only what Apple calls them says which user they are. An account with the same address is
     * left alone.
     *
     * @param requestBody The input data
     * @returns InitCreateUserOrLoginAppleResult Successful response
     * @throws ApiError
     */
    public initCreateUserOrLoginApple(
        requestBody?: InitCreateUserOrLoginAppleArgs,
    ): CancelablePromise<InitCreateUserOrLoginAppleResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/init-create-user-or-login-apple',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Sign somebody in who said yes to Apple on their phone, and up if it is their first time.
     *
     * They never left the mobile app, so unlike in a browser there is no address that they came back
     * to.
     *
     * @param requestBody The input data
     * @returns InitCreateUserOrLoginAppleResult Successful response
     * @throws ApiError
     */
    public initCreateUserOrLoginAppleNative(
        requestBody?: InitCreateUserOrLoginAppleNativeArgs,
    ): CancelablePromise<InitCreateUserOrLoginAppleResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/init-create-user-or-login-apple-native',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Sign somebody in who said yes at Google, and up if it is their first time.
     *
     * Only what Google calls them says which user they are. An account with the same address is
     * left alone.
     *
     * @param requestBody The input data
     * @returns InitCreateUserOrLoginGoogleResult Successful response
     * @throws ApiError
     */
    public initCreateUserOrLoginGoogle(
        requestBody?: InitCreateUserOrLoginGoogleArgs,
    ): CancelablePromise<InitCreateUserOrLoginGoogleResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/init-create-user-or-login-google',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Sign somebody in who said yes to Google on their phone, and up if it is their first time.
     *
     * They never left the mobile app, so unlike in a browser there is no address that they came back
     * to.
     *
     * @param requestBody The input data
     * @returns InitCreateUserOrLoginGoogleResult Successful response
     * @throws ApiError
     */
    public initCreateUserOrLoginGoogleNative(
        requestBody?: InitCreateUserOrLoginGoogleNativeArgs,
    ): CancelablePromise<InitCreateUserOrLoginGoogleResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/init-create-user-or-login-google-native',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Look at the account of whoever asks, and at what closing it would do.
     * @param requestBody The input data
     * @returns LoadUserResult Successful response
     * @throws ApiError
     */
    public loadUser(
        requestBody?: LoadUserArgs,
    ): CancelablePromise<LoadUserResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-user',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Find out what every page starts from: who is signed in, if somebody is.
     * @param requestBody The input data
     * @returns LoadTopLevelInfoResult Successful response
     * @throws ApiError
     */
    public loadTopLevelInfo(
        requestBody?: LoadTopLevelInfoArgs,
    ): CancelablePromise<LoadTopLevelInfoResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/load-top-level-info',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Sign somebody in with their email address and password.
     * @param requestBody The input data
     * @returns LoginLocalResult Successful response
     * @throws ApiError
     */
    public loginLocal(
        requestBody?: LoginLocalArgs,
    ): CancelablePromise<LoginLocalResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/login-local',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Take off a way that whoever asks signs in with, except for the last one.
     *
     * An account at Google or Apple is free for another user then.
     *
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public unlinkAuthMethod(
        requestBody?: UnlinkAuthMethodArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/unlink-auth-method',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
    /**
     * Change the name or the timezone of whoever asks.
     * @param requestBody The input data
     * @returns any Successful response / Empty body
     * @throws ApiError
     */
    public updateUser(
        requestBody?: UpdateUserArgs,
    ): CancelablePromise<any> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/update-user',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                403: `Error response for UserEmailNotVerifiedError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, UserAlreadyExistsButIsArchivedError, InvalidLoginCredentialsError, InvalidChangePasswordCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
}
