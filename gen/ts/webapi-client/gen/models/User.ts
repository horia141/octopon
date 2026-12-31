/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EmailAddress } from './EmailAddress';
import type { EntityId } from './EntityId';
import type { Timestamp } from './Timestamp';
import type { Timezone } from './Timezone';
import type { UserAuthMethod } from './UserAuthMethod';
import type { UserName } from './UserName';
import type { UserRole } from './UserRole';
/**
 * A person with an account. One that is closed is archived.
 */
export type User = {
    ref_id: EntityId;
    version: number;
    archived: boolean;
    archival_reason?: (string | null);
    created_time: Timestamp;
    last_modified_time: Timestamp;
    archived_time?: (Timestamp | null);
    email_address: EmailAddress;
    name: UserName;
    timezone: Timezone;
    role: UserRole;
    verified: boolean;
    auth_sign_up_method: UserAuthMethod;
};

