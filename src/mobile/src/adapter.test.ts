import { afterEach, describe, expect, it, vi } from "vitest";

import { frontDoorUrl, init, quit } from "~/adapter";

const phone = vi.hoisted(() => ({
  platform: "ios",
  model: "iPhone15,2",
  hideSplash: vi.fn(async () => undefined),
}));
vi.mock("@capacitor/core", () => ({
  Capacitor: { getPlatform: () => phone.platform },
}));
vi.mock("@capacitor/device", () => ({
  Device: { getInfo: async () => ({ model: phone.model }) },
}));
vi.mock("@capacitor/splash-screen", () => ({
  SplashScreen: { hide: phone.hideSplash },
}));

describe("what the shared pages need of the mobile app", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("is to take away what the phone shows first", async () => {
    await init();

    expect(phone.hideSplash).toHaveBeenCalled();
  });

  it("is no way to quit, which a phone has itself", () => {
    expect(quit).toBeNull();
  });

  it.each([
    ["iPhone15,2", "mobile-ios"],
    ["iPad13,4", "tablet-ios"],
  ])("is where to go, and what it is on an %s", async (model, appPlatform) => {
    phone.platform = "ios";
    phone.model = model;

    const url = new URL(await frontDoorUrl());

    expect(url.origin + url.pathname).toBe("https://app.example.com/frontdoor");
    expect(Object.fromEntries(url.searchParams)).toEqual({
      clientVersion: "1.2.3",
      appShell: "mobile-capacitor",
      appPlatform,
      appDistribution: "app-store",
      shellFeatures: "native-sign-in,push-notifications",
    });
  });

  it.each([
    ["ios", "http://localhost:8107", ""],
    ["ios", "https://app.example.com", "native-sign-in,push-notifications"],
    ["android", "http://10.0.2.2:8107", "native-sign-in,push-notifications"],
  ])("says what the phone can do on %s at %s", async (is, webUiUrl, can) => {
    phone.platform = is;
    vi.stubGlobal("__MOBILE__", { ...__MOBILE__, webUiUrl });

    const said = new URL(await frontDoorUrl()).searchParams;

    expect(said.get("shellFeatures")).toBe(can);
  });

  it.each([
    ["android", "native-sign-in"],
    ["ios", "native-sign-in,push-notifications"],
  ])("has notifications without Firebase only on iOS: %s", async (is, can) => {
    phone.platform = is;
    vi.stubGlobal("__MOBILE__", { ...__MOBILE__, hasFirebase: false });

    const said = new URL(await frontDoorUrl()).searchParams;

    expect(said.get("shellFeatures")).toBe(can);
  });

  it.each([
    ["a phone, also when it is turned", 915, 412, "mobile-android"],
    ["a tablet", 800, 1280, "tablet-android"],
  ])("is the same on %s with Android", async (_what, width, height, is) => {
    phone.platform = "android";
    vi.stubGlobal("screen", { width, height });

    const said = new URL(await frontDoorUrl()).searchParams;

    expect(said.get("appPlatform")).toBe(is);
    expect(said.get("appDistribution")).toBe("google-play-store");
  });
});
