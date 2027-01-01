/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { Timezone } from './Timezone';
import type { UserName } from './UserName';
/**
 * Update user args.
 */
export type UpdateUserArgs = {
    name: {
        should_change: boolean;
        value?: UserName;
    };
    timezone: {
        should_change: boolean;
        value?: Timezone;
    };
};

