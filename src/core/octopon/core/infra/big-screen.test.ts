import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { describe, expect, it } from "vitest";

import { bigScreenFor } from "#/core/infra/big-screen";

function big(appPlatform: AppPlatform, wideWindow: boolean): boolean {
  return bigScreenFor(
    {
      clientVersion: "1",
      appShell: AppShell.BROWSER,
      appPlatform,
      appDistribution: AppDistribution.WEB,
      shellFeatures: [],
    },
    wideWindow,
  );
}

describe("bigScreenFor", () => {
  it.each([
    AppPlatform.DESKTOP_MACOS,
    AppPlatform.DESKTOP_WINDOWS,
    AppPlatform.DESKTOP_LINUX,
  ])("follows the window on a computer, as on %s", (platform) => {
    expect(big(platform, true)).toBe(true);
    expect(big(platform, false)).toBe(false);
  });

  it("goes by the device elsewhere, whatever its window", () => {
    expect(big(AppPlatform.TABLET_IOS, false)).toBe(true);
    expect(big(AppPlatform.TABLET_ANDROID, false)).toBe(true);
    expect(big(AppPlatform.MOBILE_IOS, true)).toBe(false);
    expect(big(AppPlatform.MOBILE_ANDROID, true)).toBe(false);
    expect(big(AppPlatform.API, true)).toBe(false);
  });
});
