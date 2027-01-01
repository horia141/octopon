// @vitest-environment node
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { actionArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { expect, it, vi } from "vitest";

import { action } from "~/routes/app/lifecycle/link/google/native";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("@octopon/core/config-server", () => ({ GLOBAL_PROPERTIES: {} }));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { sessionCookieSecret: "test-secret" },
}));

it("connects whatever Google says is theirs", async () => {
  apiClient.useCase.linkGoogleNative.mockResolvedValue(undefined as never);

  const response = await action(
    actionArgs("/app/lifecycle/link/google/native", { code: "c" }),
  );

  expect(locationOf(response)).toBe("/app/account");
  expect(apiClient.useCase.linkGoogleNative).toHaveBeenCalledWith({
    code: "c",
  });
});
