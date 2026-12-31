/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { OauthCode } from './OauthCode';
import type { SystemUrl } from './SystemUrl';
import type { Timezone } from './Timezone';
/**
 * Init create user or login (Apple auth) use case arguments.
 */
export type InitCreateUserOrLoginAppleArgs = {
    code: OauthCode;
    ready_url: SystemUrl;
    user_timezone: Timezone;
    apple_user_json?: (string | null);
};

