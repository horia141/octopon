// @vitest-environment node
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { saveOauthState } from "@octopon/core/users/oauth/oauth-state.server";
import { expect, it, vi } from "vitest";

import { loader } from "~/routes/app/lifecycle/link/apple/link-auth";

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

it("connects whatever Apple says is theirs", async () => {
  apiClient.useCase.linkApple.mockResolvedValue(undefined as never);
  const args = loaderArgs("/app/lifecycle/link/apple/link-auth?state=s&code=c");
  args.request.headers.set("Cookie", await saveOauthState("apple", "s", true));

  expect(locationOf(await loader(args))).toBe("/app/account");
  expect(apiClient.useCase.linkApple).toHaveBeenCalledWith({
    code: "c",
    ready_url: "https://app.example.com/app/lifecycle/init/apple/ready",
  });
});
