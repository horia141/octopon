// @vitest-environment node
import { actionArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { describe, expect, it, vi } from "vitest";

import { action, loader } from "~/routes/app/lifecycle/logout";

vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

describe("the address that signs out", () => {
  it("does when posted to", async () => {
    const response = await action(actionArgs("/app/lifecycle/logout", {}));

    expect(locationOf(response)).toBe("/app/lifecycle/login/local/login");
    expect(response.headers.get("Set-Cookie")).toContain("Expires=");
  });

  it("signs no one out when only opened", async () => {
    const response = await loader();

    expect(locationOf(response)).toBe("/app");
    expect(response.headers.get("Set-Cookie")).toBeNull();
  });
});
