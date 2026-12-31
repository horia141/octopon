/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { EntityName } from './EntityName';
import type { OrganisationRole } from './OrganisationRole';
import type { Timestamp } from './Timestamp';
/**
 * That a user is in an organisation, and what they may do there.
 */
export type Membership = {
    ref_id: EntityId;
    version: number;
    archived: boolean;
    archival_reason?: (string | null);
    created_time: Timestamp;
    last_modified_time: Timestamp;
    archived_time?: (Timestamp | null);
    name: EntityName;
    organisation_ref_id: string;
    user_ref_id: EntityId;
    role: OrganisationRole;
};

