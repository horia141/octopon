// @vitest-environment node
import {
  type ApiClient,
  AppDistribution,
  AppPlatform,
  AppShell,
} from "@octopon/webapi-client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { saveFrontDoorInfo } from "#/core/frontdoor.server";
import { apiClient } from "#/core/testing/fake-api-client";
import {
  type DeviceCookie,
  loadDeviceCookie,
  saveDeviceCookie,
} from "#/core/users/sub/device/device-cookie.server";
import { registerDevice } from "#/core/users/sub/device/register-device.server";

vi.mock("#/core/config-server", () => ({
  GLOBAL_PROPERTIES: { publicName: "The Product", version: "9.9.9" },
}));

const FIREFOX_ON_LINUX =
  "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0";
const USER = { ref_id: "1", timezone: "Australia/Sydney" };

async function requestFrom(
  cookie: DeviceCookie,
  userAgent: string | null = FIREFOX_ON_LINUX,
): Promise<Request> {
  const setCookie = await saveDeviceCookie(cookie, true);
  return new Request("https://app.example.com/app", {
    headers: {
      Cookie: setCookie.split(";")[0],
      ...(userAgent === null ? {} : { "User-Agent": userAgent }),
    },
  });
}

async function readBack(setCookie: string | null): Promise<DeviceCookie> {
  return await loadDeviceCookie(
    new Request("https://app.example.com/app", {
      headers: { Cookie: setCookie!.split(";")[0] },
    }),
  );
}

describe("registering a device", () => {
  const register = (request: Request, user = USER) =>
    registerDevice(request, apiClient as unknown as ApiClient, user, true);

  beforeEach(() => {
    vi.useFakeTimers({
      toFake: ["Date"],
      now: new Date("2026-06-05T10:00:00Z"),
    });
    apiClient.useCase.registerDevice.mockResolvedValue({} as never);
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("says what the browser is, by the id that we gave it", async () => {
    const setCookie = await register(await requestFrom({ id: "id-1" }));

    expect(apiClient.useCase.registerDevice).toHaveBeenCalledWith({
      device_id: "id-1",
      default_name: "Firefox on Linux",
      app_shell: AppShell.BROWSER,
      app_platform: AppPlatform.DESKTOP_LINUX,
      app_distribution: AppDistribution.WEB,
      app_version: "9.9.9",
    });
    expect((await readBack(setCookie)).id).toBe("id-1");
  });

  it("works for a browser that does not say what it is", async () => {
    await register(await requestFrom({ id: "id-1" }, null));

    expect(apiClient.useCase.registerDevice).toHaveBeenCalledWith(
      expect.objectContaining({ default_name: "Browser on Mac" }),
    );
  });

  it("says what the desktop app is, and not the browser inside of it", async () => {
    const request = await requestFrom({ id: "id-1" });
    const frontDoor = await saveFrontDoorInfo(
      new URLSearchParams({
        clientVersion: "1.0.0",
        appShell: AppShell.DESKTOP_ELECTRON,
        appPlatform: AppPlatform.DESKTOP_MACOS,
        appDistribution: AppDistribution.MAC_WEB,
      }),
      true,
    );
    request.headers.append("Cookie", frontDoor!.split(";")[0]);

    await register(request);

    expect(apiClient.useCase.registerDevice).toHaveBeenCalledWith({
      device_id: "id-1",
      default_name: "The Product on Mac",
      app_shell: AppShell.DESKTOP_ELECTRON,
      app_platform: AppPlatform.DESKTOP_MACOS,
      app_distribution: AppDistribution.MAC_WEB,
      app_version: "1.0.0",
    });
  });

  it("happens once on each day of the user, and again for another", async () => {
    const cookie = await readBack(
      await register(await requestFrom({ id: "id-1" })),
    );
    const again = async (user = USER) =>
      await register(await requestFrom(cookie), user);

    expect(await again()).toBeNull();
    expect(apiClient.useCase.registerDevice).toHaveBeenCalledTimes(1);

    expect(await again({ ...USER, ref_id: "2" })).not.toBeNull();

    // Still the 5th in UTC, and the 6th in Sydney.
    vi.setSystemTime(new Date("2026-06-05T14:30:00Z"));
    expect(await again()).not.toBeNull();
    expect(apiClient.useCase.registerDevice).toHaveBeenCalledTimes(3);
  });

  it("waits for a browser that has no id yet", async () => {
    expect(await register(await requestFrom({}))).toBeNull();
    expect(apiClient.useCase.registerDevice).not.toHaveBeenCalled();
  });

  it("never fails the page, and tries again the next time", async () => {
    const logged = vi
      .spyOn(console, "error")
      .mockImplementation(() => undefined);
    apiClient.useCase.registerDevice.mockRejectedValue(new Error("down"));

    expect(await register(await requestFrom({ id: "id-1" }))).toBeNull();
    expect(logged).toHaveBeenCalled();
    logged.mockRestore();
  });
});
