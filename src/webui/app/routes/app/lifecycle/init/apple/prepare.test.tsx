// @vitest-environment node
import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { loadOauthState } from "@octopon/core/users/oauth/oauth-state.server";
import { expect, it, vi } from "vitest";

import { loader } from "~/routes/app/lifecycle/init/apple/prepare";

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

const PATH = "/app/lifecycle/init/apple/prepare";

it("goes to Apple, and keeps the state in the browser", async () => {
  apiClient.useCase.startAppleSignIn.mockResolvedValue({
    authorisation_url: "https://appleid.apple.com/auth/authorize?state=s.sig",
    state: "s.sig",
  });

  const response = await loader(loaderArgs(`${PATH}?timezone=UTC`));

  expect(locationOf(response)).toBe(
    "https://appleid.apple.com/auth/authorize?state=s.sig",
  );
  expect(
    await loadOauthState("apple", response.headers.get("Set-Cookie")),
  ).toBe("s.sig");
  expect(apiClient.useCase.startAppleSignIn).toHaveBeenCalledWith({
    ready_url: "https://app.example.com/app/lifecycle/init/apple/ready",
    callback_success_url:
      "http://127.0.0.1:8107/app/lifecycle/init/apple/create-or-login-user?timezone=UTC",
    callback_failure_url:
      "http://127.0.0.1:8107/app/lifecycle/login/local/login",
  });
});

it("is not there where the instance does not have Apple", async () => {
  apiClient.useCase.startAppleSignIn.mockRejectedValue(makeApiError(422));

  await expect(loader(loaderArgs(PATH))).rejects.toMatchObject({ status: 404 });
});
