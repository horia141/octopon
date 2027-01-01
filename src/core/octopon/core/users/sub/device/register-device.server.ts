import type {
  ApiClient,
  RegisterDeviceArgs,
  User,
} from "@octopon/webapi-client";

import { dayOf } from "#/core/common/timestamp";
import { GLOBAL_PROPERTIES } from "#/core/config-server";
import { loadFrontDoorInfo } from "#/core/frontdoor.server";
import {
  loadDeviceCookie,
  saveDeviceCookie,
} from "#/core/users/sub/device/device-cookie.server";
import { defaultDeviceName } from "#/core/users/sub/device/device-name";

/**
 * Puts the device that a request comes from in the list of the user's, once a day
 * and whenever something about it changes. Gives the cookie to set, or null when
 * there is nothing new.
 *
 * A failure is logged and goes no further: the list is not worth a page.
 */
export async function registerDevice(
  request: Request,
  apiClient: ApiClient,
  user: Pick<User, "ref_id" | "timezone">,
  secure: boolean,
): Promise<string | null> {
  try {
    const cookie = await loadDeviceCookie(request);
    if (cookie.id === undefined) {
      return null;
    }

    const frontDoor = await loadFrontDoorInfo(
      GLOBAL_PROPERTIES.version,
      request,
    );
    const args: RegisterDeviceArgs = {
      device_id: cookie.id,
      default_name: defaultDeviceName(
        frontDoor,
        request.headers.get("User-Agent") ?? "",
        GLOBAL_PROPERTIES.publicName,
      ),
      app_shell: frontDoor.appShell,
      app_platform: frontDoor.appPlatform,
      app_distribution: frontDoor.appDistribution,
      app_version: frontDoor.clientVersion,
    };
    const today = dayOf(new Date().toISOString(), user.timezone);
    const registered = JSON.stringify([user.ref_id, today, args]);
    if (cookie.registered === registered) {
      return null;
    }

    await apiClient.useCase.registerDevice(args);
    return await saveDeviceCookie({ ...cookie, registered }, secure);
  } catch (error) {
    console.error("Could not register the device", error);
    return null;
  }
}
