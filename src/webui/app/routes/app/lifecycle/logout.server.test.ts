// @vitest-environment node
import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
import { disconnectDevice } from "@octopon/core/notifications/notifications.server";
import { locationOf } from "@octopon/core/testing/route-page";
import { expect, it, vi } from "vitest";

import { logoutAndRedirect } from "~/routes/app/lifecycle/logout.server";
import { commitSession, getSession } from "~/sessions";

vi.mock("@octopon/core/notifications/notifications.server", () => ({
  disconnectDevice: vi.fn(async () => null),
}));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

it("signing out ends the session and goes to sign in", async () => {
  const session = await getSession(null);
  session.set(AUTH_TOKEN_NAME, "t");
  const request = new Request("http://site/app/lifecycle/logout", {
    headers: { Cookie: (await commitSession(session)).split(";")[0] },
  });

  const response = await logoutAndRedirect(request);

  expect(locationOf(response)).toBe("/app/lifecycle/login/local/login");
  const cookie = response.headers.get("Set-Cookie");
  expect(cookie).toContain("Expires=Thu, 01 Jan 1970");
  expect((await getSession(cookie)).has(AUTH_TOKEN_NAME)).toBe(false);
});

it("signing out stops the notifications on the device too", async () => {
  vi.mocked(disconnectDevice).mockResolvedValueOnce("device=1");

  const response = await logoutAndRedirect(
    new Request("http://site/app/lifecycle/logout"),
  );

  expect(response.headers.getSetCookie()).toEqual([
    expect.stringContaining("Expires=Thu, 01 Jan 1970"),
    "device=1",
  ]);
});

it("signing out can go on with something else", async () => {
  const response = await logoutAndRedirect(
    new Request("http://site/app/lifecycle/logout"),
    "/app/lifecycle/invite/1",
  );

  expect(locationOf(response)).toBe("/app/lifecycle/invite/1");
});
