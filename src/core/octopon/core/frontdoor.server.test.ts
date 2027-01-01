// @vitest-environment node
import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { describe, expect, it } from "vitest";

import { inferFrontDoorInfo } from "#/core/frontdoor.server";

describe("the front door", () => {
  it("is a browser with the version of the site", () => {
    expect(inferFrontDoorInfo("1.2.3", null)).toEqual({
      clientVersion: "1.2.3",
      appShell: AppShell.BROWSER,
      appPlatform: AppPlatform.DESKTOP_MACOS,
      appDistribution: AppDistribution.WEB,
    });
  });

  it.each([
    ["Mozilla/5.0 (iPhone; CPU iPhone OS 19_0)", AppPlatform.MOBILE_IOS],
    ["Mozilla/5.0 (iPad; CPU OS 19_0)", AppPlatform.TABLET_IOS],
    ["Mozilla/5.0 (Linux; Android 16) Mobile", AppPlatform.MOBILE_ANDROID],
    ["Mozilla/5.0 (Linux; Android 16)", AppPlatform.TABLET_ANDROID],
    ["Mozilla/5.0 (X11; Linux x86_64)", AppPlatform.DESKTOP_LINUX],
    ["Mozilla/5.0 (X11; CrOS x86_64 14541)", AppPlatform.DESKTOP_LINUX],
    ["Mozilla/5.0 (Windows NT 10.0; Win64)", AppPlatform.DESKTOP_WINDOWS],
    ["Mozilla/5.0 (Macintosh; Intel Mac OS X)", AppPlatform.DESKTOP_MACOS],
  ])("knows what %s is", (userAgent, platform) => {
    expect(inferFrontDoorInfo("1.2.3", userAgent).appPlatform).toBe(platform);
  });
});
