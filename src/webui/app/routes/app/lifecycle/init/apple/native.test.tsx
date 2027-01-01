// @vitest-environment node
import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { actionArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { expect, it, vi } from "vitest";

import { action } from "~/routes/app/lifecycle/init/apple/native";
import { getSession } from "~/sessions";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("@octopon/core/config-server", () => ({ GLOBAL_PROPERTIES: {} }));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { sessionCookieSecret: "test-secret" },
}));

it("signs in whoever Apple says it is", async () => {
  apiClient.useCase.initCreateUserOrLoginAppleNative.mockResolvedValue({
    auth_token_ext: "t",
    is_new: true,
    user: { verified: true },
  } as never);

  const response = await action(
    actionArgs("/app/lifecycle/init/apple/native?timezone=Europe/Bucharest", {
      code: "c",
      user: "{}",
    }),
  );

  expect(
    apiClient.useCase.initCreateUserOrLoginAppleNative,
  ).toHaveBeenCalledWith({
    code: "c",
    user_timezone: "Europe/Bucharest",
    apple_user_json: "{}",
  });
  expect(locationOf(response)).toBe("/app");
  const session = await getSession(response.headers.get("Set-Cookie"));
  expect(session.get(AUTH_TOKEN_NAME)).toBe("t");
});
