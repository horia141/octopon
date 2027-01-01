// @vitest-environment node
import { describe, expect, it } from "vitest";

import { DEVICE_COOKIE_NAME } from "#/core/infra/names";
import {
  ensureDeviceCookie,
  loadDeviceCookie,
  saveDeviceCookie,
} from "#/core/users/sub/device/device-cookie.server";

function requestWith(setCookie?: string): Request {
  return new Request("https://app.example.com/app", {
    headers: setCookie ? { Cookie: setCookie.split(";")[0] } : {},
  });
}

describe("the cookie of a device", () => {
  it("has what was saved", async () => {
    const saved = { id: "id-1", registered: "yes", pushed: "mark" };

    const setCookie = await saveDeviceCookie(saved, true);

    expect(await loadDeviceCookie(requestWith(setCookie))).toEqual(saved);
  });

  it("is out of the reach of scripts, and lasts a year", async () => {
    const setCookie = await saveDeviceCookie({ id: "id-1" }, true);

    expect(setCookie).toContain("HttpOnly");
    expect(setCookie).toContain("Secure");
    expect(setCookie).toContain("SameSite=Lax");
    expect(setCookie).toContain("Max-Age=31536000");
    expect(setCookie).not.toContain("Domain");
    expect(await saveDeviceCookie({ id: "id-1" }, false)).not.toContain(
      "Secure",
    );
  });

  it("has nothing when there is none, or one that makes no sense", async () => {
    expect(await loadDeviceCookie(requestWith())).toEqual({});
    expect(
      await loadDeviceCookie(requestWith(`${DEVICE_COOKIE_NAME}=nonsense`)),
    ).toEqual({});
  });
});

describe("the id of a browser", () => {
  it("is random, and given once", async () => {
    const setCookie = await ensureDeviceCookie(requestWith(), true);
    const ofAnother = await ensureDeviceCookie(requestWith(), true);

    const { id } = await loadDeviceCookie(requestWith(setCookie!));
    expect(id).toMatch(/^[0-9a-f-]{36}$/);
    expect(await loadDeviceCookie(requestWith(ofAnother!))).not.toEqual({ id });
    expect(await ensureDeviceCookie(requestWith(setCookie!), true)).toBeNull();
  });
});
