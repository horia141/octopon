// @vitest-environment node
import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loadRecoveryToken } from "@octopon/core/users/recovery-token.server";
import { expect, it, vi } from "vitest";

import { signUp } from "~/routes/app/lifecycle/init/local/sign-up.server";
import { getSession } from "~/sessions";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

it("signing up gives a session and a recovery token", async () => {
  apiClient.useCase.initCreateUserLocal.mockResolvedValue({
    new_user: { ref_id: "1" },
    auth_token_ext: "t",
    recovery_token: "rt",
  } as never);

  const { user, authToken, headers } = await signUp(
    new Request("http://site/"),
    {
      userEmailAddress: "ada@example.com",
      userName: "Ada",
      userTimezone: "Europe/London",
      authPassword: "secret",
      authPasswordRepeat: "secret",
    },
  );

  expect(user.ref_id).toBe("1");
  expect(authToken).toBe("t");
  const [session, recoveryToken] = headers.getSetCookie();
  expect((await getSession(session)).get(AUTH_TOKEN_NAME)).toBe("t");
  expect(await loadRecoveryToken(recoveryToken)).toBe("rt");
});
