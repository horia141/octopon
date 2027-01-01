import { AppPlatform, AppShell } from "@octopon/webapi-client";
import { describe, expect, it } from "vitest";

import {
  defaultDeviceName,
  deviceKind,
  platformName,
} from "#/core/users/sub/device/device-name";

const CHROMIUM = "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0";

describe("the name of a platform", () => {
  it.each([
    [AppPlatform.DESKTOP_MACOS, "Mac"],
    [AppPlatform.DESKTOP_WINDOWS, "Windows"],
    [AppPlatform.DESKTOP_LINUX, "Linux"],
    [AppPlatform.MOBILE_IOS, "iPhone"],
    [AppPlatform.TABLET_IOS, "iPad"],
    [AppPlatform.MOBILE_ANDROID, "Android phone"],
    [AppPlatform.TABLET_ANDROID, "Android tablet"],
    [AppPlatform.API, "Unknown"],
  ])("for %s is %s", (platform, name) => {
    expect(platformName(platform)).toBe(name);
  });
});

describe("the name that a device starts with", () => {
  it.each([
    [`${CHROMIUM} Safari/537.36`, "Chrome"],
    [`${CHROMIUM} Safari/537.36 Edg/131.0.0.0`, "Edge"],
    [`${CHROMIUM} Mobile Safari/537.36 EdgA/131.0.0.0`, "Edge"],
    [`${CHROMIUM} Safari/537.36 OPR/116.0.0.0`, "Opera"],
    [`SamsungBrowser/27.0 ${CHROMIUM} Safari/537.36`, "Samsung Internet"],
    ["Gecko/20100101 Firefox/133.0", "Firefox"],
    ["AppleWebKit/605.1.15 FxiOS/133.0 Mobile/15E148 Safari/605", "Firefox"],
    ["AppleWebKit/605.1.15 CriOS/131.0 Mobile/15E148 Safari/604", "Chrome"],
    ["AppleWebKit/605.1.15 Version/18.1 Safari/605.1.15", "Safari"],
    ["", "Browser"],
  ])("goes by the browser of %s", (userAgent, browser) => {
    const frontDoor = {
      appShell: AppShell.BROWSER,
      appPlatform: AppPlatform.DESKTOP_WINDOWS,
    };

    expect(defaultDeviceName(frontDoor, userAgent, "The Product")).toBe(
      `${browser} on Windows`,
    );
  });

  it.each([
    [
      AppShell.DESKTOP_ELECTRON,
      AppPlatform.DESKTOP_MACOS,
      "The Product on Mac",
    ],
    [AppShell.MOBILE_CAPACITOR, AppPlatform.TABLET_IOS, "The Product on iPad"],
  ])("is that of the product in %s", (appShell, appPlatform, name) => {
    expect(
      defaultDeviceName({ appShell, appPlatform }, CHROMIUM, "The Product"),
    ).toBe(name);
  });
});

describe("what a device is", () => {
  it.each([
    [AppShell.BROWSER, AppPlatform.DESKTOP_LINUX, "Browser on Linux"],
    [
      AppShell.DESKTOP_ELECTRON,
      AppPlatform.DESKTOP_MACOS,
      "Desktop app on Mac",
    ],
    [AppShell.MOBILE_CAPACITOR, AppPlatform.MOBILE_IOS, "Mobile app on iPhone"],
    [AppShell.API, AppPlatform.API, "Unknown"],
  ])("is told for %s", (app_shell, app_platform, kind) => {
    expect(deviceKind({ app_shell, app_platform })).toBe(kind);
  });
});
