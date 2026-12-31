/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Organisation } from './Organisation';
import type { User } from './User';
import type { UserAuthMethod } from './UserAuthMethod';
/**
 * Load user result.
 */
export type LoadUserResult = {
    user: User;
    auth_methods: Array<UserAuthMethod>;
    organisations_that_go: Array<Organisation>;
    organisations_without_owner: Array<Organisation>;
};

