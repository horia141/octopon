/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AuthTokenExt } from './AuthTokenExt';
import type { User } from './User';
/**
 * Init create user or login (Google auth) use case result.
 */
export type InitCreateUserOrLoginGoogleResult = {
    user: User;
    is_new: boolean;
    auth_token_ext: AuthTokenExt;
};

