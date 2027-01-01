import { afterEach, describe, expect, it, vi } from "vitest";

import { frontDoorUrl, init, quit } from "~/adapter";

describe("what the shared pages need of the desktop app", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("is where to go, which was decided when it was built", async () => {
    vi.stubGlobal("window", {});
    await init();

    expect(await frontDoorUrl()).toBe(
      "https://app.example.com/frontdoor?clientVersion=1.2.3",
    );
  });

  it("says that it has notifications, where the app can have them", async () => {
    vi.stubGlobal("window", { octoponDesktop: {} });

    expect(await frontDoorUrl()).toBe(
      "https://app.example.com/frontdoor?clientVersion=1.2.3&shellFeatures=push-notifications",
    );
  });

  it("is a way to quit, by closing the window", () => {
    const close = vi.fn();
    vi.stubGlobal("window", { close });

    quit();

    expect(close).toHaveBeenCalled();
  });
});
