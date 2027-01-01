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
import { aDevice } from "@octopon/core/users/sub/device/testing/device";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/account/devices/$deviceId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/account/devices/1";
const PARAMS = { deviceId: "1" };
const RENAME = { intent: "row", row: "name", name: "The old laptop" };

describe("a device", () => {
  it("is loaded", async () => {
    const loaded = { device: aDevice() };
    apiClient.useCase.loadDevice.mockResolvedValue(loaded);

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toBe(loaded);
    expect(apiClient.useCase.loadDevice).toHaveBeenCalledWith({ ref_id: "1" });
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
      loaderData: { device: aDevice() },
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

    await user.type(screen.getByRole("textbox", { name: "Name" }), "!");
    await user.tab();

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "row", row: "name", name: "Chrome on Windows!" });
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening this device.",
  });
});
