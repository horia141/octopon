import { AppPlatform, AppShell } from "@octopon/webapi-client";

import type { FrontDoorInfo } from "#/core/frontdoor.server";

// Most browsers say they are also Chrome and Safari, so those come last. The
// ones on iPhones and iPads go by names of their own.
const BROWSERS: [RegExp, string][] = [
  [/Edg(e|A|iOS)?\//, "Edge"],
  [/OPR\/|OPT\//, "Opera"],
  [/SamsungBrowser\//, "Samsung Internet"],
  [/Firefox\/|FxiOS\//, "Firefox"],
  [/Chrome\/|CriOS\//, "Chrome"],
  [/Safari\//, "Safari"],
];

/** What people call the kind of machine a platform is. */
export function platformName(platform: AppPlatform): string {
  switch (platform) {
    case AppPlatform.DESKTOP_MACOS:
      return "Mac";
    case AppPlatform.DESKTOP_WINDOWS:
      return "Windows";
    case AppPlatform.DESKTOP_LINUX:
      return "Linux";
    case AppPlatform.MOBILE_IOS:
      return "iPhone";
    case AppPlatform.TABLET_IOS:
      return "iPad";
    case AppPlatform.MOBILE_ANDROID:
      return "Android phone";
    case AppPlatform.TABLET_ANDROID:
      return "Android tablet";
    case AppPlatform.API:
      return "Unknown";
  }
}

/**
 * What a device is called until the user names it, as in "Chrome on Windows". The
 * desktop and mobile apps go by the name of the product.
 */
export function defaultDeviceName(
  frontDoor: Pick<FrontDoorInfo, "appShell" | "appPlatform">,
  userAgent: string,
  publicName: string,
): string {
  const browser =
    BROWSERS.find(([says]) => says.test(userAgent))?.[1] ?? "Browser";
  const what = frontDoor.appShell === AppShell.BROWSER ? browser : publicName;
  return `${what} on ${platformName(frontDoor.appPlatform)}`;
}

/** What a device is, whatever the user calls it, as in "Browser on Windows". */
export function deviceKind(device: {
  app_shell: AppShell;
  app_platform: AppPlatform;
}): string {
  const on = platformName(device.app_platform);
  switch (device.app_shell) {
    case AppShell.BROWSER:
      return `Browser on ${on}`;
    case AppShell.DESKTOP_ELECTRON:
      return `Desktop app on ${on}`;
    case AppShell.MOBILE_CAPACITOR:
      return `Mobile app on ${on}`;
    case AppShell.API:
      return on;
  }
}
