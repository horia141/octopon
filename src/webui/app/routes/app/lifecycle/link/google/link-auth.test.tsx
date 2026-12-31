// @vitest-environment node
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { saveOauthState } from "@octopon/core/users/oauth/oauth-state.server";
import { expect, it, vi } from "vitest";

import { loader } from "~/routes/app/lifecycle/link/google/link-auth";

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

it("connects whatever Google says is theirs", async () => {
  apiClient.useCase.linkGoogle.mockResolvedValue(undefined as never);
  const args = loaderArgs(
    "/app/lifecycle/link/google/link-auth?state=s&code=c",
  );
  args.request.headers.set("Cookie", await saveOauthState("google", "s", true));

  expect(locationOf(await loader(args))).toBe("/app/account");
  expect(apiClient.useCase.linkGoogle).toHaveBeenCalledWith({
    code: "c",
    ready_url: "http://127.0.0.1:8107/app/lifecycle/init/google/ready",
  });
});
