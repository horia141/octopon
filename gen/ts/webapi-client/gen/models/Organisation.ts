/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { OrganisationName } from './OrganisationName';
import type { Timestamp } from './Timestamp';
/**
 * Those who work on the same apps: a company, a team or one person.
 */
export type Organisation = {
    ref_id: EntityId;
    version: number;
    archived: boolean;
    archival_reason?: (string | null);
    created_time: Timestamp;
    last_modified_time: Timestamp;
    archived_time?: (Timestamp | null);
    name: OrganisationName;
};

