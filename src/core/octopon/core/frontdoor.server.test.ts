// @vitest-environment node
import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { describe, expect, it } from "vitest";

import { loadFrontDoorInfo, saveFrontDoorInfo } from "#/core/frontdoor.server";

function requestWith(headers: Record<string, string>): Request {
  return new Request("https://app.example.com/app", { headers });
}

describe("how somebody came in a browser", () => {
  it("is with the version of the site", async () => {
    expect(await loadFrontDoorInfo("1.2.3", requestWith({}))).toEqual({
      clientVersion: "1.2.3",
      appShell: AppShell.BROWSER,
      appPlatform: AppPlatform.DESKTOP_MACOS,
      appDistribution: AppDistribution.WEB,
      shellFeatures: [],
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
  ])("is on what %s says it is", async (userAgent, platform) => {
    const info = await loadFrontDoorInfo(
      "1.2.3",
      requestWith({ "User-Agent": userAgent }),
    );

    expect(info.appPlatform).toBe(platform);
  });
});

describe("how somebody came through the front door", () => {
  const SAID = {
    clientVersion: "1.0.0",
    appShell: AppShell.DESKTOP_ELECTRON,
    appPlatform: AppPlatform.DESKTOP_MACOS,
    appDistribution: AppDistribution.MAC_WEB,
  };

  it("is what the app said, for as long as it is open", async () => {
    const cookie = await saveFrontDoorInfo(new URLSearchParams(SAID), true);

    expect(cookie).toMatch(/; HttpOnly; Secure; SameSite=Lax$/u);
    expect(cookie).not.toMatch(/Max-Age|Expires/u);
    const request = requestWith({
      Cookie: cookie!.split(";")[0],
      "User-Agent": "X11",
    });
    expect(await loadFrontDoorInfo("1.2.3", request)).toEqual({
      ...SAID,
      shellFeatures: [],
    });
  });

  it("says what the app can do, and asks no more of one that does not", async () => {
    const cookie = await saveFrontDoorInfo(
      new URLSearchParams({ ...SAID, shellFeatures: "native-sign-in,newer" }),
      true,
    );
    const request = requestWith({ Cookie: cookie!.split(";")[0] });

    expect(await loadFrontDoorInfo("1.2.3", request)).toEqual({
      ...SAID,
      shellFeatures: ["native-sign-in", "newer"],
    });
  });

  it.each([
    ["nothing", {}],
    ["a version that is none", { ...SAID, clientVersion: "new" }],
    [
      "a browser, which does not come this way",
      { ...SAID, appShell: "browser" },
    ],
    ["a program that uses the API", { ...SAID, appShell: "api" }],
    ["a machine we don't know", { ...SAID, appPlatform: "fridge" }],
  ])("is not remembered when it says %s", async (_what, said) => {
    expect(
      await saveFrontDoorInfo(
        new URLSearchParams(said as Record<string, string>),
        true,
      ),
    ).toBeNull();
  });
});
