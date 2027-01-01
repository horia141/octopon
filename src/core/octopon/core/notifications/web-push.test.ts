import { afterEach, describe, expect, it, vi } from "vitest";

import { PushSupport } from "#/core/notifications/push-support";
import {
  PUBLIC_KEY,
  PUSH_ADDRESS,
  stubBrowserPush,
  stubNoBrowserPush,
} from "#/core/notifications/testing/browser-push";
import {
  currentWebPushAddress,
  onWebPushClick,
  subscribeToWebPush,
  webPushSupport,
} from "#/core/notifications/web-push";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("whether a browser can get notifications", () => {
  it("is so in one that has web push", () => {
    stubBrowserPush();

    expect(webPushSupport()).toBe(PushSupport.READY);
  });

  it("is not once the user said no", () => {
    stubBrowserPush({ permission: "denied" });

    expect(webPushSupport()).toBe(PushSupport.BLOCKED);
  });

  it("is not in one without", () => {
    stubNoBrowserPush();

    expect(webPushSupport()).toBe(PushSupport.NONE);
  });
});

describe("subscribing", () => {
  it("gives the address to push to", async () => {
    const { pushManager, serviceWorker } = stubBrowserPush();

    expect(await subscribeToWebPush(PUBLIC_KEY)).toBe(PUSH_ADDRESS);
    expect(serviceWorker.register).toHaveBeenCalledWith("/service-worker.js");
    expect(pushManager.subscribe).toHaveBeenCalledWith({
      userVisibleOnly: true,
      applicationServerKey: Uint8Array.from([0xfb, 0xff, 0xbf]),
    });
  });

  it("drops a subscription from before, which may be dead", async () => {
    const { pushManager, unsubscribe } = stubBrowserPush({ subscribed: true });

    await subscribeToWebPush(PUBLIC_KEY);

    expect(unsubscribe).toHaveBeenCalled();
    expect(pushManager.subscribe).toHaveBeenCalled();
  });

  it.each(["denied", "default"] as const)(
    "registers nothing when the answer is %s",
    async (answer) => {
      const { serviceWorker } = stubBrowserPush({ answer });

      expect(await subscribeToWebPush(PUBLIC_KEY)).toBeNull();
      expect(serviceWorker.register).not.toHaveBeenCalled();
    },
  );

  it("fails with the browser", async () => {
    const { pushManager } = stubBrowserPush();
    pushManager.subscribe.mockRejectedValue(new Error("No push service"));

    await expect(subscribeToWebPush(PUBLIC_KEY)).rejects.toThrow(
      "No push service",
    );
  });
});

describe("the address of a browser", () => {
  it("is where it gets its notifications", async () => {
    stubBrowserPush({ permission: "granted", subscribed: true });

    expect(await currentWebPushAddress()).toBe(PUSH_ADDRESS);
  });

  it("is none before it subscribed", async () => {
    stubBrowserPush({ permission: "granted" });

    expect(await currentWebPushAddress()).toBeUndefined();
  });

  it("is none with no service worker", async () => {
    const { serviceWorker } = stubBrowserPush({ permission: "granted" });
    serviceWorker.getRegistration.mockResolvedValue(undefined as never);

    expect(await currentWebPushAddress()).toBeUndefined();
  });

  it("is none for a user who has not allowed it, and asks them nothing", async () => {
    const { notification } = stubBrowserPush({ subscribed: true });

    expect(await currentWebPushAddress()).toBeUndefined();
    expect(notification.requestPermission).not.toHaveBeenCalled();
  });

  it("is none where there is no web push", async () => {
    stubNoBrowserPush();

    expect(await currentWebPushAddress()).toBeUndefined();
  });
});

describe("clicking a notification in a browser", () => {
  const say = (serviceWorker: EventTarget, data: unknown) =>
    serviceWorker.dispatchEvent(new MessageEvent("message", { data }));

  it("tells what the service worker says it opens, until it is stopped", () => {
    const serviceWorker = new EventTarget();
    vi.stubGlobal("navigator", { serviceWorker });
    const onClick = vi.fn();
    const stop = onWebPushClick(onClick);

    say(serviceWorker, { type: "open-page", path: "/app/account" });
    say(serviceWorker, { type: "other", path: "/app" });
    say(serviceWorker, null);
    stop();
    say(serviceWorker, { type: "open-page", path: "/app" });

    expect(onClick.mock.calls).toEqual([["/app/account"]]);
  });

  it("is nothing in a browser with no service workers", () => {
    vi.stubGlobal("navigator", {});

    expect(() => onWebPushClick(vi.fn())()).not.toThrow();
  });
});
