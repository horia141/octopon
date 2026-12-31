/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EmailAddress } from './EmailAddress';
import type { EntityId } from './EntityId';
import type { EntityName } from './EntityName';
import type { InviteExternalId } from './InviteExternalId';
import type { InviteNote } from './InviteNote';
import type { OrganisationRole } from './OrganisationRole';
import type { Timestamp } from './Timestamp';
/**
 * An offer to join an organisation, for one email address. One that is revoked is archived.
 */
export type Invite = {
    ref_id: EntityId;
    version: number;
    archived: boolean;
    archival_reason?: (string | null);
    created_time: Timestamp;
    last_modified_time: Timestamp;
    archived_time?: (Timestamp | null);
    name: EntityName;
    organisation_ref_id: string;
    external_id: InviteExternalId;
    email_address: EmailAddress;
    role: OrganisationRole;
    note?: (InviteNote | null);
    invited_by_user_ref_id: EntityId;
    expires_time: Timestamp;
    used_by_user_ref_id?: (EntityId | null);
};

