// @vitest-environment node
import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { saveOauthState } from "@octopon/core/users/oauth/oauth-state.server";
import { expect, it, vi } from "vitest";

import { loader } from "~/routes/app/lifecycle/init/google/create-or-login-user";
import { getSession } from "~/sessions";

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

it("signs in whoever Google says it is", async () => {
  apiClient.useCase.initCreateUserOrLoginGoogle.mockResolvedValue({
    auth_token_ext: "t",
    is_new: true,
    user: { verified: true },
  } as never);
  const args = loaderArgs(
    "/app/lifecycle/init/google/create-or-login-user?state=s&code=c&timezone=Europe/Bucharest",
  );
  args.request.headers.set("Cookie", await saveOauthState("google", "s", true));

  const response = await loader(args);

  expect(apiClient.useCase.initCreateUserOrLoginGoogle).toHaveBeenCalledWith({
    code: "c",
    ready_url: "http://127.0.0.1:8107/app/lifecycle/init/google/ready",
    user_timezone: "Europe/Bucharest",
  });
  expect(locationOf(response)).toBe("/app");
  const [cookie] = response.headers.getSetCookie();
  expect((await getSession(cookie)).get(AUTH_TOKEN_NAME)).toBe("t");
});
