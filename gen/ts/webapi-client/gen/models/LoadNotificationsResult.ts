/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { DeviceNotifications } from './DeviceNotifications';
import type { PushChannel } from './PushChannel';
/**
 * Load notifications result.
 */
export type LoadNotificationsResult = {
    devices: Array<DeviceNotifications>;
    channels: Array<PushChannel>;
    web_push_public_key?: (string | null);
};

