/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Organisation } from './Organisation';
import type { User } from './User';
/**
 * Load user result.
 */
export type LoadUserResult = {
    user: User;
    organisations_that_go: Array<Organisation>;
    organisations_without_owner: Array<Organisation>;
};

