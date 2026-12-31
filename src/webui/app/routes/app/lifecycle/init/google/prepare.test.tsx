// @vitest-environment node
import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { loadOauthState } from "@octopon/core/users/oauth/oauth-state.server";
import { expect, it, vi } from "vitest";

import { loader } from "~/routes/app/lifecycle/init/google/prepare";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("@octopon/core/config-server", () => ({
  GLOBAL_PROPERTIES: { env: "local" },
}));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    webUiUrl: "http://127.0.0.1:8107",
    sessionCookieSecure: false,
    sessionCookieSecret: "test-secret",
  },
}));

const PATH = "/app/lifecycle/init/google/prepare";

it("goes to Google, and keeps the state in the browser", async () => {
  apiClient.useCase.startGoogleSignIn.mockResolvedValue({
    authorisation_url: "https://accounts.google.com/auth?state=s.sig",
    state: "s.sig",
  });

  const response = await loader(loaderArgs(`${PATH}?timezone=UTC`));

  expect(locationOf(response)).toBe(
    "https://accounts.google.com/auth?state=s.sig",
  );
  expect(
    await loadOauthState("google", response.headers.get("Set-Cookie")),
  ).toBe("s.sig");
  expect(apiClient.useCase.startGoogleSignIn).toHaveBeenCalledWith({
    ready_url: "http://127.0.0.1:8107/app/lifecycle/init/google/ready",
    callback_success_url:
      "http://127.0.0.1:8107/app/lifecycle/init/google/create-or-login-user?timezone=UTC",
    callback_failure_url:
      "http://127.0.0.1:8107/app/lifecycle/login/local/login",
  });
});

it("is not there where the instance does not have Google", async () => {
  apiClient.useCase.startGoogleSignIn.mockRejectedValue(makeApiError(422));

  await expect(loader(loaderArgs(PATH))).rejects.toMatchObject({ status: 404 });
});
