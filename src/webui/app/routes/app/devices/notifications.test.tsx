// @vitest-environment node
import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { actionArgs } from "@octopon/core/testing/route-args";
import {
  type DeviceCookie,
  loadDeviceCookie,
  saveDeviceCookie,
} from "@octopon/core/users/sub/device/device-cookie.server";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/devices/notifications";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { sessionCookieSecure: true },
}));

const PATH = "/app/devices/notifications";

describe("saying where a device gets its notifications", () => {
  async function post(
    intent: string,
    cookie: DeviceCookie = { id: "id-1", pushed: "old" },
  ) {
    const args = actionArgs(PATH, {
      intent,
      pushAddress: "web-push {}",
      mark: "new mark",
    });
    args.request.headers.set(
      "Cookie",
      (await saveDeviceCookie(cookie, true)).split(";")[0],
    );
    return await page.action(args);
  }

  it.each([
    ["turn-on", "turnOnNotifications"],
    ["reconnect", "reconnectNotifications"],
  ] as const)("does %s, and keeps the mark", async (intent, useCase) => {
    apiClient.useCase[useCase].mockResolvedValue(null as never);

    const result = (await post(intent)) as {
      data: unknown;
      init: { headers: Record<string, string> };
    };

    expect(apiClient.useCase[useCase]).toHaveBeenCalledWith({
      device_id: "id-1",
      push_address: "web-push {}",
    });
    expect(result.data).toEqual({ theType: "no-error-no-data" });
    const kept = await loadDeviceCookie(
      new Request("https://app.example.com/", {
        headers: { Cookie: result.init.headers["Set-Cookie"].split(";")[0] },
      }),
    );
    expect(kept).toEqual({ id: "id-1", pushed: "new mark" });
  });

  it("needs a device that has an id", async () => {
    expect(await post("turn-on", {})).toMatchObject({
      theType: "some-error-no-data",
      globalError: expect.stringContaining("Load the page again"),
    });
  });

  it("says why the server refused to turn them on", async () => {
    apiClient.useCase.turnOnNotifications.mockRejectedValue(
      makeApiError(422, validationErrorBody("push_address", "Unknown")),
    );

    expect(await post("turn-on")).toMatchObject({
      theType: "some-error-no-data",
      fieldErrors: { "/push_address": "Unknown" },
    });
  });

  it("only logs a failure to reconnect, as nobody asked for it", async () => {
    const logged = vi.spyOn(console, "error").mockImplementation(() => {});
    apiClient.useCase.reconnectNotifications.mockRejectedValue(
      makeApiError(500),
    );

    expect(await post("reconnect")).toEqual({ theType: "no-error-no-data" });
    expect(logged).toHaveBeenCalled();
  });
});
