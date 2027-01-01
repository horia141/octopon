/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EmailAddress } from './EmailAddress';
import type { InviteNote } from './InviteNote';
import type { InviteStatus } from './InviteStatus';
import type { OrganisationName } from './OrganisationName';
import type { OrganisationRole } from './OrganisationRole';
import type { UserName } from './UserName';
/**
 * Open invite result.
 */
export type OpenInviteResult = {
    status: InviteStatus;
    email_address: EmailAddress;
    organisation_name: OrganisationName;
    role: OrganisationRole;
    note?: (InviteNote | null);
    invited_by_name: UserName;
    invited_by_email_address: EmailAddress;
};

