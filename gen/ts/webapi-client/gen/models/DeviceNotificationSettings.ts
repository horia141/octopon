/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { PushAddress } from './PushAddress';
import type { Timestamp } from './Timestamp';
/**
 * Whether a device gets notifications, and where they are sent to.
 *
 * A device has none of these until its user turns notifications on there.
 *
 */
export type DeviceNotificationSettings = {
    created_time: Timestamp;
    last_modified_time: Timestamp;
    device_ref_id: string;
    user_ref_id: EntityId;
    is_on: boolean;
    push_address?: (PushAddress | null);
};

