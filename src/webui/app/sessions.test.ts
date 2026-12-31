// @vitest-environment node
import { SESSION_COOKIE_NAME } from "@octopon/core/infra/names";
import { describe, expect, it, vi } from "vitest";

import { commitSession, destroySession, getSession } from "~/sessions";

vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

describe("the session", () => {
  it("is kept in a signed, host-only cookie that scripts cannot read", async () => {
    const session = await getSession(null);
    session.set("token", "t");

    const cookie = await commitSession(session);

    expect(cookie.startsWith(`${SESSION_COOKIE_NAME}=`)).toBe(true);
    expect(cookie).toContain("Max-Age=2592000");
    expect(cookie).toContain("Path=/");
    expect(cookie).toContain("HttpOnly");
    expect(cookie).toContain("Secure");
    expect(cookie).toContain("SameSite=Lax");
    expect(cookie).not.toContain("Domain");
  });

  it("is read back from its cookie", async () => {
    const session = await getSession(null);
    session.set("token", "t");
    const cookie = (await commitSession(session)).split(";")[0];

    expect((await getSession(cookie)).get("token")).toBe("t");
  });

  it("is not read from a cookie someone else signed", async () => {
    const session = await getSession(null);
    session.set("token", "t");
    const [name, value] = (await commitSession(session))
      .split(";")[0]
      .split("=");
    const tampered = `${name}=${value.slice(0, -4)}AAAA`;

    expect((await getSession(tampered)).has("token")).toBe(false);
  });

  it("is ended by a cookie that has expired", async () => {
    const cookie = await destroySession(await getSession(null));

    expect(cookie).toContain("Expires=Thu, 01 Jan 1970");
  });
});
