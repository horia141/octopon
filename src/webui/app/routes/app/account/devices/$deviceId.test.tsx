import {
  loadNotifications,
  type Notifications,
} from "@octopon/core/notifications/notifications.server";
import { stubBrowserPush } from "@octopon/core/notifications/testing/browser-push";
import { anOffering } from "@octopon/core/notifications/testing/phone-push";
import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { actionArgs, loaderArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  recordPosts,
} from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { loadDeviceCookie } from "@octopon/core/users/sub/device/device-cookie.server";
import { aDevice } from "@octopon/core/users/sub/device/testing/device";
import { PushAnswer } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/account/devices/$deviceId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

vi.mock("@octopon/core/notifications/notifications.server", () => ({
  loadNotifications: vi.fn(async () => null),
}));
vi.mock("@octopon/core/users/sub/device/device-cookie.server", () => ({
  loadDeviceCookie: vi.fn(async () => ({})),
}));

const PATH = "/app/account/devices/1";
const PARAMS = { deviceId: "1" };
const NOTIFICATIONS: Notifications = {
  devices: [
    { device_ref_id: "1", is_on: true, is_connected: true },
    { device_ref_id: "2", is_on: false, is_connected: true },
  ],
  ...anOffering(),
};
const RENAME = { intent: "row", row: "name", name: "The old laptop" };

describe("a device", () => {
  it("is loaded", async () => {
    apiClient.useCase.loadDevice.mockResolvedValue({ device: aDevice() });

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual({
      device: aDevice(),
      isCurrent: false,
      notifications: null,
    });
    expect(apiClient.useCase.loadDevice).toHaveBeenCalledWith({ ref_id: "1" });
  });

  it("is known to be the one in use, and with who gets notifications", async () => {
    apiClient.useCase.loadDevice.mockResolvedValue({ device: aDevice() });
    vi.mocked(loadDeviceCookie).mockResolvedValueOnce({
      id: aDevice().device_id,
    });
    vi.mocked(loadNotifications).mockResolvedValueOnce(NOTIFICATIONS);

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toMatchObject({
      isCurrent: true,
      notifications: NOTIFICATIONS,
    });
  });

  it("is not there once it was not used for long, or is somebody else's", async () => {
    apiClient.useCase.loadDevice.mockRejectedValue(makeApiError(410));

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it("is renamed", async () => {
    apiClient.useCase.renameDevice.mockResolvedValue(undefined as never);

    const result = await page.action(actionArgs(PATH, RENAME, PARAMS));

    expect(apiClient.useCase.renameDevice).toHaveBeenCalledWith({
      ref_id: "1",
      name: "The old laptop",
    });
    expect(result).toMatchObject({ theType: "no-error-no-data" });
  });

  it.each([
    ["true", true],
    ["false", false],
  ])("has its notifications switched: %s", async (isOn, is_on) => {
    apiClient.useCase.switchDeviceNotifications.mockResolvedValue(
      undefined as never,
    );

    const row = { intent: "row", row: "notifications", isOn };
    const result = await page.action(actionArgs(PATH, row, PARAMS));

    expect(apiClient.useCase.switchDeviceNotifications).toHaveBeenCalledWith({
      device_ref_id: "1",
      is_on,
    });
    expect(result).toMatchObject({ theType: "no-error-no-data" });
  });

  it("is sent a test, and gives what came of it", async () => {
    apiClient.useCase.sendTestNotification.mockResolvedValue({
      answer: PushAnswer.SENT,
    });

    const result = await page.action(
      actionArgs(PATH, { intent: "send-test" }, PARAMS),
    );

    expect(apiClient.useCase.sendTestNotification).toHaveBeenCalledWith({
      device_ref_id: "1",
    });
    expect(result).toMatchObject({ data: { answer: "sent" } });
  });

  it("says what the server refused", async () => {
    apiClient.useCase.renameDevice.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "It is too long")),
    );

    expect(await page.action(actionArgs(PATH, RENAME, PARAMS))).toMatchObject({
      theType: "some-error-no-data",
      globalError: "It is too long",
    });
  });
});

describe("a device, shown", () => {
  it("says what it is, and saves its name when that is left", async () => {
    const posts = recordPosts();
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { device: aDevice(), isCurrent: true, notifications: null },
      action: posts.action,
      wrapper: signedInPage(),
    });

    expect(
      await screen.findByRole("textbox", { name: "What it is" }),
    ).toHaveValue("Browser on Windows");
    expect(screen.getByRole("textbox", { name: "First used" })).toHaveValue(
      "Jan 2, 2026",
    );
    expect(screen.getByRole("textbox", { name: "Last used" })).toHaveValue(
      "Jun 5, 2026",
    );

    expect(screen.queryByText("Notifications")).toBeNull();

    await user.type(screen.getByRole("textbox", { name: "Name" }), "!");
    await user.tab();

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "row", row: "name", name: "Chrome on Windows!" });
  });

  it.each([
    ["1", true],
    ["2", false],
  ])("shows its own notifications, for device %s", async (ref_id, isOn) => {
    stubBrowserPush();
    renderRoute(page, {
      path: PATH,
      loaderData: {
        device: aDevice({ ref_id }),
        isCurrent: false,
        notifications: NOTIFICATIONS,
      },
      wrapper: signedInPage(),
    });

    const onOrOff = await screen.findByRole("switch", {
      name: "Notifications on this device",
    });
    expect((onOrOff as HTMLInputElement).checked).toBe(isOn);
    vi.unstubAllGlobals();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening this device.",
  });
});
