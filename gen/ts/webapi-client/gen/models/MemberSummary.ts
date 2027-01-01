/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EmailAddress } from './EmailAddress';
import type { EntityId } from './EntityId';
import type { OrganisationRole } from './OrganisationRole';
import type { Timestamp } from './Timestamp';
import type { UserName } from './UserName';
/**
 * What the members of an organisation see of each other.
 */
export type MemberSummary = {
    ref_id: EntityId;
    user_ref_id: EntityId;
    name: UserName;
    email_address: EmailAddress;
    role: OrganisationRole;
    joined_time: Timestamp;
};

