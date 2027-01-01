/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { OauthCode } from './OauthCode';
import type { Timezone } from './Timezone';
/**
 * Init create user or login (Apple auth, native) use case arguments.
 */
export type InitCreateUserOrLoginAppleNativeArgs = {
    code: OauthCode;
    user_timezone: Timezone;
    apple_user_json?: (string | null);
};

