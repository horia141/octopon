// @vitest-environment node
import { describe, expect, it } from "vitest";

import {
  clearOauthState,
  loadOauthState,
  saveOauthState,
} from "#/core/users/oauth/oauth-state.server";

describe("the state of somebody who is at Google or Apple", () => {
  it("is what they left with", async () => {
    const kept = await saveOauthState("google", "s.sig", true);

    expect(await loadOauthState("google", kept.split(";")[0])).toBe("s.sig");
    expect(await loadOauthState("google", null)).toBeNull();
  });

  it("is kept for each of them", async () => {
    const kept = await saveOauthState("apple", "s.sig", true);

    expect(kept).toContain("Path=/app/lifecycle/init/apple");
    expect(await loadOauthState("google", kept.split(";")[0])).toBeNull();
  });

  it("stays in that browser, for a short while", async () => {
    const kept = await saveOauthState("google", "s", true);

    expect(kept).toContain("Path=/app/lifecycle/init/google");
    expect(kept).toContain("HttpOnly");
    expect(kept).toContain("SameSite=Lax");
    expect(kept).toContain("Max-Age=600");
    expect(kept).toContain("Secure");
    expect(kept).not.toContain("Domain");
    expect(await saveOauthState("google", "s", false)).not.toContain("Secure");
  });

  it("is forgotten once they are back", async () => {
    const cleared = await clearOauthState("google", true);

    expect(cleared).toContain("Max-Age=0");
    expect(cleared).toContain("Path=/app/lifecycle/init/google");
    expect(await loadOauthState("google", cleared.split(";")[0])).toBeNull();
  });
});
