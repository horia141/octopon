/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { HealthCheckArgs } from '../models/HealthCheckArgs';
import type { HealthCheckResult } from '../models/HealthCheckResult';
import type { CancelablePromise } from '../core/CancelablePromise';
import type { BaseHttpRequest } from '../core/BaseHttpRequest';
export class HealthService {
    constructor(public readonly httpRequest: BaseHttpRequest) {}
    /**
     * Find out whether ThoughtForge works, down to its database.
     * @param requestBody The input data
     * @returns HealthCheckResult Successful response
     * @throws ApiError
     */
    public healthCheck(
        requestBody?: HealthCheckArgs,
    ): CancelablePromise<HealthCheckResult> {
        return this.httpRequest.request({
            method: 'POST',
            url: '/health-check',
            body: requestBody,
            mediaType: 'application/json',
            errors: {
                400: `Error response for EntityAlreadyExistsError`,
                401: `Error response for ExpiredAuthTokenError`,
                404: `Error response for EntityNotFoundError`,
                406: `Error response for UnavailableGloballyError, UnavailableForComponentError, UnavailableForContextError`,
                410: `Error response for UserNotFoundError`,
                422: `Error response for JSONDecodeError, InputValidationError, MultiInputValidationError, RealmDecodingError, UserAlreadyExistsError, InvalidLoginCredentialsError, InvalidResetPasswordCredentialsError`,
                426: `Error response for InvalidAuthTokenError`,
            },
        });
    }
}
