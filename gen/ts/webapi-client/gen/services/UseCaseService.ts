/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { CreateEmailVerificationAttemptArgs } from '../models/CreateEmailVerificationAttemptArgs';
import type { CreateOrganisationArgs } from '../models/CreateOrganisationArgs';
import type { CreateOrganisationResult } from '../models/CreateOrganisationResult';
import type { FindOrganisationsArgs } from '../models/FindOrganisationsArgs';
import type { FindOrganisationsResult } from '../models/FindOrganisationsResult';
import type { InitCreateUserLocalArgs } from '../models/InitCreateUserLocalArgs';
import type { InitCreateUserLocalResult } from '../models/InitCreateUserLocalResult';
import type { LoadOrganisationArgs } from '../models/LoadOrganisationArgs';
import type { LoadOrganisationResult } from '../models/LoadOrganisationResult';
import type { LoadTopLevelInfoArgs } from '../models/LoadTopLevelInfoArgs';
import type { LoadTopLevelInfoResult } from '../models/LoadTopLevelInfoResult';
import type { LoginLocalArgs } from '../models/LoginLocalArgs';
import type { LoginLocalResult } from '../models/LoginLocalResult';
import type { ResetPasswordArgs } from '../models/ResetPasswordArgs';
import type { ResetPasswordResult } from '../models/ResetPasswordResult';
import type { VerifyEmailVerificationAttemptArgs } from '../models/VerifyEmailVerificationAttemptArgs';
import type { VerifyEmailVerificationAttemptResult } from '../models/VerifyEmailVerificationAttemptResult';
import type { CancelablePromise } from '../core/CancelablePromise';
import type { BaseHttpRequest } from '../core/BaseHttpRequest';
export class UseCaseService {
    constructor(public readonly httpRequest: BaseHttpRequest) {}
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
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
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError, UserEmailAlreadyVerifiedError, NoActiveEmailVerificationAttemptError`,
                426: `Error response for InvalidAuthTokenError`,
                429: `Error response for TooManyEmailVerificationAttemptsError`,
                502: `Error response for EmailSendError`,
            },
        });
    }
}
