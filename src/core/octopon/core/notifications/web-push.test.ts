import { afterEach, describe, expect, it, vi } from "vitest";

import {
  PUBLIC_KEY,
  PUSH_ADDRESS,
  stubBrowserPush,
  stubNoBrowserPush,
} from "#/core/notifications/testing/browser-push";
import {
  currentPushAddress,
  pushAddressMark,
  PushSupport,
  pushSupport,
  subscribeToPush,
} from "#/core/notifications/web-push";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("whether a browser can get notifications", () => {
  it("is so in one that has web push", () => {
    stubBrowserPush();

    expect(pushSupport()).toBe(PushSupport.READY);
  });

  it("is not once the user said no", () => {
    stubBrowserPush({ permission: "denied" });

    expect(pushSupport()).toBe(PushSupport.BLOCKED);
  });

  it("is not in one without", () => {
    stubNoBrowserPush();

    expect(pushSupport()).toBe(PushSupport.NONE);
  });
});

describe("subscribing", () => {
  it("gives the address to push to", async () => {
    const { pushManager, serviceWorker } = stubBrowserPush();

    expect(await subscribeToPush(PUBLIC_KEY)).toEqual({
      outcome: "subscribed",
      pushAddress: PUSH_ADDRESS,
    });
    expect(serviceWorker.register).toHaveBeenCalledWith("/service-worker.js");
    expect(pushManager.subscribe).toHaveBeenCalledWith({
      userVisibleOnly: true,
      applicationServerKey: Uint8Array.from([0xfb, 0xff, 0xbf]),
    });
  });

  it("drops a subscription from before, which may be dead", async () => {
    const { pushManager, unsubscribe } = stubBrowserPush({ subscribed: true });

    await subscribeToPush(PUBLIC_KEY);

    expect(unsubscribe).toHaveBeenCalled();
    expect(pushManager.subscribe).toHaveBeenCalled();
  });

  it.each(["denied", "default"] as const)(
    "registers nothing when the answer is %s",
    async (answer) => {
      const { serviceWorker } = stubBrowserPush({ answer });

      expect(await subscribeToPush(PUBLIC_KEY)).toEqual({
        outcome: "not-allowed",
      });
      expect(serviceWorker.register).not.toHaveBeenCalled();
    },
  );

  it("fails with the browser, and logs why", async () => {
    const { pushManager } = stubBrowserPush();
    pushManager.subscribe.mockRejectedValue(new Error("No push service"));
    const logged = vi.spyOn(console, "error").mockImplementation(() => {});

    expect(await subscribeToPush(PUBLIC_KEY)).toEqual({ outcome: "failed" });
    expect(logged).toHaveBeenCalled();
  });
});

describe("the address of a browser", () => {
  it("is where it gets its notifications", async () => {
    stubBrowserPush({ permission: "granted", subscribed: true });

    expect(await currentPushAddress()).toBe(PUSH_ADDRESS);
  });

  it("is none before it subscribed", async () => {
    stubBrowserPush({ permission: "granted" });

    expect(await currentPushAddress()).toBeUndefined();
  });

  it("is none with no service worker", async () => {
    const { serviceWorker } = stubBrowserPush({ permission: "granted" });
    serviceWorker.getRegistration.mockResolvedValue(undefined as never);

    expect(await currentPushAddress()).toBeUndefined();
  });

  it("is none for a user who has not allowed it, and asks them nothing", async () => {
    const { notification } = stubBrowserPush({ subscribed: true });

    expect(await currentPushAddress()).toBeUndefined();
    expect(notification.requestPermission).not.toHaveBeenCalled();
  });

  it("is none where there is no web push", async () => {
    stubNoBrowserPush();

    expect(await currentPushAddress()).toBeUndefined();
  });
});

describe("the mark of an address", () => {
  it("is the 64 bit FNV-1a of the user and the address", () => {
    // That of nothing but the colon, from the definition of FNV-1a.
    expect(pushAddressMark("", "")).toBe("af63b74c8601adad");
    expect(pushAddressMark("7", PUSH_ADDRESS)).toMatch(/^[0-9a-f]{16}$/);
  });

  it("is another for another user or address", () => {
    const mark = pushAddressMark("7", PUSH_ADDRESS);

    expect(pushAddressMark("7", PUSH_ADDRESS)).toBe(mark);
    expect(pushAddressMark("8", PUSH_ADDRESS)).not.toBe(mark);
    expect(pushAddressMark("7", `${PUSH_ADDRESS} `)).not.toBe(mark);
  });
});
