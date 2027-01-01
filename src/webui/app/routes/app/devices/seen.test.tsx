// @vitest-environment node
import { noErrorNoData } from "@octopon/core/infra/action-result";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { actionArgs } from "@octopon/core/testing/route-args";
import { registerDevice } from "@octopon/core/users/sub/device/register-device.server";
import { beforeEach, describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/devices/seen";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("@octopon/core/users/sub/device/register-device.server", () => ({
  registerDevice: vi.fn(async () => null),
}));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { sessionCookieSecure: true },
}));

const PATH = "/app/devices/seen";
const ADA = { ref_id: "1", timezone: "Europe/London" };

describe("a page that is still used", () => {
  beforeEach(() => {
    apiClient.useCase.loadUser.mockResolvedValue({ user: ADA } as never);
  });

  it("registers its device again, and keeps what it is told", async () => {
    vi.mocked(registerDevice).mockResolvedValueOnce("device=1");
    const args = actionArgs(PATH, {});

    const { data, init } = await page.action(args);

    expect(registerDevice).toHaveBeenCalledWith(
      args.request,
      apiClient,
      ADA,
      true,
    );
    expect(data).toEqual(noErrorNoData());
    expect(init?.headers).toEqual({ "Set-Cookie": "device=1" });
  });

  it("sets nothing when another tab said so already", async () => {
    const { init } = await page.action(actionArgs(PATH, {}));

    expect(init).toBeNull();
  });
});
