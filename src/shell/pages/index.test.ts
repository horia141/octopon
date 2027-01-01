import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { openPage } from "#/shell/testing/open-page";

const { frontDoorUrl, init } = vi.hoisted(() => ({
  frontDoorUrl: vi.fn<() => Promise<string>>(),
  init: vi.fn(async () => undefined),
}));
vi.mock("#adapter", () => ({ frontDoorUrl, init, quit: null }));

const FRONT_DOOR = "https://app.example.com/frontdoor?clientVersion=1.2.3";

describe("the page while the web UI loads", () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ["setTimeout"] });
    frontDoorUrl.mockResolvedValue(FRONT_DOOR);
    init.mockClear();
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it("goes to the front door, and says which server that is", async () => {
    const location = await openPage("index");

    expect(init).toHaveBeenCalled();
    expect(location.href).toBe(FRONT_DOOR);
    expect(document.body.textContent).toContain("Opening app.example.com");
    expect(location.replace).not.toHaveBeenCalled();
  });

  it("gives up when there is no answer", async () => {
    const location = await openPage("index");

    vi.advanceTimersByTime(10_000);

    expect(location.replace).toHaveBeenCalledWith(
      "error.html?reason=timeout&detail=10",
    );
  });

  it("says so when it does not know where to go", async () => {
    frontDoorUrl.mockRejectedValue("no address");

    const location = await openPage("index");

    expect(location.replace).toHaveBeenCalledWith(
      "error.html?reason=not-started&detail=no+address",
    );
    expect(location.href).toBe("");
  });
});
