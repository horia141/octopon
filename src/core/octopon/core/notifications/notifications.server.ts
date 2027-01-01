import {
  type ApiClient,
  type DeviceNotifications,
  OctoponNotificationsBackend,
} from "@octopon/webapi-client";

import { GLOBAL_PROPERTIES } from "#/core/config-server";
import type { PushOffering } from "#/core/notifications/push-offering";
import {
  loadDeviceCookie,
  saveDeviceCookie,
} from "#/core/users/sub/device/device-cookie.server";

/** What the pages need to show and change who gets notifications where. */
export interface Notifications extends PushOffering {
  /** Only of the devices that the user ever turned them on for. */
  devices: DeviceNotifications[];
}

/**
 * On which devices the user gets notifications, or null on an instance that has
 * none, which shows nothing about them either.
 */
export async function loadNotifications(
  apiClient: ApiClient,
): Promise<Notifications | null> {
  if (
    GLOBAL_PROPERTIES.notificationsBackend !== OctoponNotificationsBackend.PUSH
  ) {
    return null;
  }
  const { devices, channels, web_push_public_key } =
    await apiClient.useCase.loadNotifications({});
  return { devices, channels, publicKey: web_push_public_key ?? null };
}

/**
 * Stops the notifications on the device that a request comes from, as whoever is
 * signed in there signs out. Gives the cookie to set, or null for a device that was
 * getting none.
 *
 * Signing out works whatever happens here, so a failure is logged and goes no
 * further. That they are on is kept, for when the user signs in there again.
 */
export async function disconnectDevice(
  request: Request,
  getApiClient: () => Promise<ApiClient>,
  secure: boolean,
): Promise<string | null> {
  const { pushed, ...cookie } = await loadDeviceCookie(request);
  if (pushed === undefined || cookie.id === undefined) {
    return null;
  }
  try {
    const apiClient = await getApiClient();
    await apiClient.useCase.disconnectNotifications({ device_id: cookie.id });
  } catch (error) {
    // A redirect to sign in is a session that is over already.
    if (!(error instanceof Response)) {
      console.error("Could not disconnect the device", error);
    }
  }
  return await saveDeviceCookie(cookie, secure);
}
