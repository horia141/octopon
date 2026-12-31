// @vitest-environment node
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { actionArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { expect, it, vi } from "vitest";

import { action } from "~/routes/app/lifecycle/init/apple/ready";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("@octopon/core/config-server", () => ({ GLOBAL_PROPERTIES: {} }));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    webUiUrl: "https://app.example.com",
    sessionCookieSecret: "test-secret",
  },
}));

const PATH = "/app/lifecycle/init/apple/ready";

it("asks the server about the state, and goes on with the code", async () => {
  apiClient.useCase.checkAppleSignIn.mockResolvedValue({
    callback_success_url: "https://app.example.com/success",
    callback_failure_url: "https://app.example.com/failure",
  });

  expect(
    locationOf(
      await action(actionArgs(PATH, { state: "s.sig", code: "c", user: "{}" })),
    ),
  ).toBe("https://app.example.com/success?state=s.sig&code=c&user=%7B%7D");
  expect(apiClient.useCase.checkAppleSignIn).toHaveBeenCalledWith({
    state: "s.sig",
  });
});

it("needs a state", async () => {
  await expect(action(actionArgs(PATH, {}))).rejects.toMatchObject({
    status: 400,
  });
});
