import { screen } from "@testing-library/dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { openPage } from "#/shell/testing/open-page";

const adapter = vi.hoisted(() => ({
  init: vi.fn(async () => undefined),
  quit: null as (() => void) | null,
}));
vi.mock("#adapter", () => adapter);

describe("the page when the web UI can't be opened", () => {
  afterEach(() => {
    adapter.quit = null;
    vi.unstubAllGlobals();
  });

  it("says why, and can try again", async () => {
    const location = await openPage("error", "?reason=server-error&detail=502");

    expect(adapter.init).toHaveBeenCalled();
    expect(screen.getByRole("heading")).toHaveTextContent(
      "The Product can't be opened",
    );
    expect(screen.getByRole("alert")).toHaveTextContent("error 502");

    screen.getByRole("button", { name: "Try again" }).click();
    expect(location.href).toBe("index.html");
  });

  it("can quit only where a page can do that", async () => {
    await openPage("error");
    expect(screen.queryByRole("button", { name: "Quit" })).toBeNull();

    adapter.quit = vi.fn();
    await openPage("error");
    screen.getByRole("button", { name: "Quit" }).click();
    expect(adapter.quit).toHaveBeenCalled();
  });
});
