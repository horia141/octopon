// @vitest-environment node
import { loadFrontDoorInfo } from "@octopon/core/frontdoor.server";
import { locationOf } from "@octopon/core/testing/route-page";
import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { describe, expect, it, vi } from "vitest";

import { loader } from "~/routes/frontdoor";

vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { sessionCookieSecure: true },
}));

const SAID = {
  clientVersion: "1.0.0",
  appShell: AppShell.DESKTOP_ELECTRON,
  appPlatform: AppPlatform.DESKTOP_MACOS,
  appDistribution: AppDistribution.MAC_WEB,
  shellFeatures: "native-sign-in",
};

async function enter(said: Record<string, string>): Promise<Response> {
  const url = new URL("https://app.example.com/frontdoor");
  url.search = new URLSearchParams(said).toString();
  return await loader({ url } as Parameters<typeof loader>[0]);
}

describe("the front door", () => {
  it("leads to the app, which then knows what it is in", async () => {
    const response = await enter(SAID);

    expect(locationOf(response)).toBe("/app");
    const Cookie = response.headers.get("Set-Cookie")!.split(";")[0];
    expect(
      await loadFrontDoorInfo(
        "9.9.9",
        new Request("https://app.example.com/app", { headers: { Cookie } }),
      ),
    ).toEqual({ ...SAID, shellFeatures: ["native-sign-in"] });
  });

  it("lets in what says nothing of use, as a browser", async () => {
    const response = await enter({ ...SAID, appShell: "api" });

    expect(locationOf(response)).toBe("/app");
    expect(response.headers.get("Set-Cookie")).toBeNull();
  });
});
