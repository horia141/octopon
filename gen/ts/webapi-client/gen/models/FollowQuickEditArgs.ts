/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { RunEventId } from './RunEventId';
/**
 * Follow quick edit args.
 */
export type FollowQuickEditArgs = {
    organisation_ref_id: EntityId;
    ref_id: EntityId;
    after?: (RunEventId | null);
};

