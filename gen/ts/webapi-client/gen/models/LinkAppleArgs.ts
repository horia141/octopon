/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { OauthCode } from './OauthCode';
import type { SystemUrl } from './SystemUrl';
/**
 * Link (Apple auth) use case arguments.
 */
export type LinkAppleArgs = {
    code: OauthCode;
    ready_url: SystemUrl;
};

