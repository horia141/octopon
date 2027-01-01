import { AppPlatform } from "@octopon/webapi-client";

import type { FrontDoorInfo } from "#/core/frontdoor.server";

/**
 * Whether the app is laid out for a big screen, with the columns side by side,
 * rather than for a phone, one screen at a time. `wideWindow` is whether the
 * window is wide, which only matters on a desktop, where it can be any size.
 */
export function bigScreenFor(
  frontDoorInfo: FrontDoorInfo,
  wideWindow: boolean,
): boolean {
  switch (frontDoorInfo.appPlatform) {
    case AppPlatform.DESKTOP_MACOS:
    case AppPlatform.DESKTOP_WINDOWS:
    case AppPlatform.DESKTOP_LINUX:
      return wideWindow;
    case AppPlatform.TABLET_IOS:
    case AppPlatform.TABLET_ANDROID:
      return true;
    case AppPlatform.MOBILE_IOS:
    case AppPlatform.MOBILE_ANDROID:
    case AppPlatform.API:
      return false;
  }
}
