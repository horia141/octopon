// @vitest-environment node
import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { loadOauthState } from "@octopon/core/users/oauth/oauth-state.server";
import { expect, it, vi } from "vitest";

import { loader } from "~/routes/app/lifecycle/link/apple/prepare";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("@octopon/core/config-server", () => ({
  GLOBAL_PROPERTIES: {
    env: "local",
    hostedGlobalWebUiUrl: "https://app.example.com",
  },
}));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    webUiUrl: "http://127.0.0.1:8107",
    sessionCookieSecure: false,
    sessionCookieSecret: "test-secret",
  },
}));

const PATH = "/app/lifecycle/link/apple/prepare";

it("goes to Apple, and keeps the state in the browser", async () => {
  apiClient.useCase.startAppleSignIn.mockResolvedValue({
    authorisation_url: "https://apple.example.com/auth?state=s.sig",
    state: "s.sig",
  });

  const response = await loader(loaderArgs(PATH));

  expect(locationOf(response)).toBe(
    "https://apple.example.com/auth?state=s.sig",
  );
  expect(
    await loadOauthState("apple", response.headers.get("Set-Cookie")),
  ).toBe("s.sig");
  expect(apiClient.useCase.startAppleSignIn).toHaveBeenCalledWith({
    ready_url: "https://app.example.com/app/lifecycle/init/apple/ready",
    callback_success_url:
      "http://127.0.0.1:8107/app/lifecycle/link/apple/link-auth",
    callback_failure_url: "http://127.0.0.1:8107/app/account",
  });
});

it("is not there where the instance does not have Apple", async () => {
  apiClient.useCase.startAppleSignIn.mockRejectedValue(makeApiError(422));

  await expect(loader(loaderArgs(PATH))).rejects.toMatchObject({ status: 404 });
});
