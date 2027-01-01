import { act, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { NotificationOpener } from "#/core/notifications/component/notification-opener";
import { renderWithProviders } from "#/core/testing/render";

const APPS = "/app/organisations/12/apps";

let serviceWorker: EventTarget;

beforeEach(() => {
  serviceWorker = new EventTarget();
  vi.stubGlobal("navigator", { serviceWorker });
});

afterEach(() => {
  vi.unstubAllGlobals();
});

function open() {
  return renderWithProviders(<NotificationOpener />, {
    path: "/start",
    routes: [
      { path: "/app", Component: () => "the home page" },
      { path: APPS, Component: () => "the apps" },
    ],
  });
}

function say(data: unknown) {
  act(() => {
    serviceWorker.dispatchEvent(new MessageEvent("message", { data }));
  });
}

describe("NotificationOpener", () => {
  it("goes to the page the service worker says", async () => {
    open();

    say({ type: "open-page", path: `${APPS}?from=push` });

    expect(await screen.findByText("the apps")).toBeInTheDocument();
  });

  it("stays on a page that it is on already", async () => {
    vi.stubGlobal("location", new URL(`http://localhost${APPS}`));
    open();

    say({ type: "open-page", path: APPS });

    await new Promise((resolve) => setTimeout(resolve, 20));
    expect(screen.queryByText("the apps")).toBeNull();
  });

  it.each([
    ["another site", `https://example.com${APPS}`],
    ["another site, with less to it", `//example.com${APPS}`],
    ["no address at all", "http://"],
    ["nothing", undefined],
  ])("goes home for %s", async (_what, path) => {
    vi.stubGlobal("location", new URL(`http://localhost${APPS}`));
    open();

    say({ type: "open-page", path });

    expect(await screen.findByText("the home page")).toBeInTheDocument();
  });

  it("stops with the page", () => {
    const remove = vi.spyOn(serviceWorker, "removeEventListener");
    const { unmount } = open();

    unmount();

    expect(remove).toHaveBeenCalledWith("message", expect.any(Function));
  });
});
