/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { OauthCode } from './OauthCode';
import type { SystemUrl } from './SystemUrl';
import type { Timezone } from './Timezone';
/**
 * Init create user or login (Google auth) use case arguments.
 */
export type InitCreateUserOrLoginGoogleArgs = {
    code: OauthCode;
    ready_url: SystemUrl;
    user_timezone: Timezone;
};

