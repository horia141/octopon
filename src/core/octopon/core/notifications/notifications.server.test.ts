// @vitest-environment node
import {
  type ApiClient,
  OctoponNotificationsBackend,
  PushChannel,
} from "@octopon/webapi-client";
import { describe, expect, it, vi } from "vitest";

import {
  disconnectDevice,
  loadNotifications,
} from "#/core/notifications/notifications.server";
import { apiClient } from "#/core/testing/fake-api-client";
import {
  type DeviceCookie,
  loadDeviceCookie,
  saveDeviceCookie,
} from "#/core/users/sub/device/device-cookie.server";

const { globalProperties } = vi.hoisted(() => ({
  globalProperties: { notificationsBackend: "" },
}));
vi.mock("#/core/config-server", () => ({
  GLOBAL_PROPERTIES: globalProperties,
}));

describe("loading who gets notifications where", () => {
  const load = () => loadNotifications(apiClient as unknown as ApiClient);
  const devices = [{ device_ref_id: "1", is_on: true, is_connected: true }];

  it("gives what there is, on an instance that has them", async () => {
    globalProperties.notificationsBackend = OctoponNotificationsBackend.PUSH;
    apiClient.useCase.loadNotifications.mockResolvedValue({
      devices,
      channels: [PushChannel.WEB_PUSH],
      web_push_public_key: "key",
    });

    expect(await load()).toEqual({
      devices,
      channels: [PushChannel.WEB_PUSH],
      publicKey: "key",
    });
  });

  it("has no key for browsers where they can't be reached", async () => {
    globalProperties.notificationsBackend = OctoponNotificationsBackend.PUSH;
    apiClient.useCase.loadNotifications.mockResolvedValue({
      devices,
      channels: [PushChannel.APPLE],
      web_push_public_key: null,
    });

    expect(await load()).toEqual({
      devices,
      channels: [PushChannel.APPLE],
      publicKey: null,
    });
  });

  it("asks for nothing on an instance that has none", async () => {
    globalProperties.notificationsBackend = OctoponNotificationsBackend.NOOP;

    expect(await load()).toBeNull();
    expect(apiClient.useCase.loadNotifications).not.toHaveBeenCalled();
  });
});

describe("disconnecting the device of who signs out", () => {
  const NOTIFIED = { id: "id-1", registered: "today", pushed: "mark" };

  function requestWith(setCookie: string) {
    return new Request("https://app.example.com/app/lifecycle/logout", {
      headers: { Cookie: setCookie.split(";")[0] },
    });
  }

  async function disconnect(
    cookie: DeviceCookie,
    getApiClient = async () => apiClient as unknown as ApiClient,
  ) {
    const setCookie = await disconnectDevice(
      requestWith(await saveDeviceCookie(cookie, true)),
      getApiClient,
      true,
    );
    return setCookie && (await loadDeviceCookie(requestWith(setCookie)));
  }

  it("stops the notifications there, and forgets that there was an address", async () => {
    apiClient.useCase.disconnectNotifications.mockResolvedValue(null as never);

    expect(await disconnect(NOTIFIED)).toEqual({
      id: "id-1",
      registered: "today",
    });
    expect(apiClient.useCase.disconnectNotifications).toHaveBeenCalledWith({
      device_id: "id-1",
    });
  });

  it.each([
    ["was getting none", { id: "id-1" }],
    ["has no id", { pushed: "mark" }],
  ])("asks for nothing for a device that %s", async (_what, cookie) => {
    expect(await disconnect(cookie)).toBeNull();
    expect(apiClient.useCase.disconnectNotifications).not.toHaveBeenCalled();
  });

  it("logs a failure and goes on, so they can always sign out", async () => {
    const logged = vi.spyOn(console, "error").mockImplementation(() => {});
    apiClient.useCase.disconnectNotifications.mockRejectedValue(
      new Error("down"),
    );

    expect(await disconnect(NOTIFIED)).not.toHaveProperty("pushed");
    expect(logged).toHaveBeenCalled();
  });

  it("has nothing to say of a session that is over", async () => {
    const logged = vi.spyOn(console, "error").mockImplementation(() => {});

    expect(
      await disconnect(NOTIFIED, async () => {
        throw new Response(null, { status: 302 });
      }),
    ).not.toHaveProperty("pushed");
    expect(logged).not.toHaveBeenCalled();
  });
});
