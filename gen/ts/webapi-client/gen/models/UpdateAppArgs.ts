/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AppDescription } from './AppDescription';
import type { AppName } from './AppName';
import type { EntityId } from './EntityId';
/**
 * Update app args.
 */
export type UpdateAppArgs = {
    organisation_ref_id: EntityId;
    ref_id: EntityId;
    name: {
        should_change: boolean;
        value?: AppName;
    };
    description: {
        should_change: boolean;
        value?: (AppDescription | null);
    };
};

