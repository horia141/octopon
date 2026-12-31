/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EmailAddress } from './EmailAddress';
import type { EntityId } from './EntityId';
import type { InviteNote } from './InviteNote';
import type { OrganisationRole } from './OrganisationRole';
/**
 * Create invite args.
 */
export type CreateInviteArgs = {
    organisation_ref_id: EntityId;
    email_address: EmailAddress;
    role: OrganisationRole;
    note?: (InviteNote | null);
};

