/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AdminUserSummary } from './AdminUserSummary';
import type { UserAuthMethod } from './UserAuthMethod';
/**
 * Admin load user result.
 */
export type AdminLoadUserResult = {
    user: AdminUserSummary;
    auth_methods: Array<UserAuthMethod>;
};

