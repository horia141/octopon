import { AppPlatform, AppShell, PushChannel } from "@octopon/webapi-client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import {
  currentPushAddress,
  onNotificationOpened,
  pushAddressMark,
  pushSupport,
  subscribeToPush,
} from "#/core/notifications/push";
import { PushSupport } from "#/core/notifications/push-support";
import {
  PUSH_ADDRESS,
  stubBrowserPush,
} from "#/core/notifications/testing/browser-push";
import {
  A_DEVICE_TOKEN,
  anApp,
  anOffering,
  listening,
  PushNotifications,
  stubPhonePush,
} from "#/core/notifications/testing/phone-push";

vi.mock(
  "@capacitor/push-notifications",
  () => import("#/core/notifications/testing/phone-push"),
);

const A_BROWSER = anApp({ appShell: AppShell.BROWSER, shellFeatures: [] });
const AN_IPHONE = anApp();
const AN_ANDROID = anApp({ appPlatform: AppPlatform.TABLET_ANDROID });
const A_MAC = anApp({
  appShell: AppShell.DESKTOP_ELECTRON,
  appPlatform: AppPlatform.DESKTOP_MACOS,
});

const mac = { pushToken: vi.fn(), onNotificationClick: vi.fn() };

beforeEach(() => {
  vi.clearAllMocks();
  window.localStorage.clear();
  // What is inside of an app may say that it has web push too.
  stubBrowserPush({ permission: "granted", subscribed: true });
  stubPhonePush();
  mac.pushToken.mockResolvedValue("0a1b");
  window.octoponDesktop = mac;
});

afterEach(() => {
  delete window.octoponDesktop;
  vi.unstubAllGlobals();
});

describe("how notifications get to a device", () => {
  it.each([
    ["a browser", A_BROWSER, PushChannel.WEB_PUSH, PUSH_ADDRESS],
    ["an iPhone", AN_IPHONE, PushChannel.APPLE, `apple ${A_DEVICE_TOKEN}`],
    ["Android", AN_ANDROID, PushChannel.FIREBASE, `firebase ${A_DEVICE_TOKEN}`],
    ["a Mac", A_MAC, PushChannel.APPLE, "apple 0a1b"],
  ])("on %s", async (_what, frontDoor, channel, pushAddress) => {
    const only = anOffering({ channels: [channel] });
    const others = anOffering({
      channels: Object.values(PushChannel).filter((it) => it !== channel),
    });

    expect(await pushSupport(frontDoor, only)).toBe(PushSupport.READY);
    expect(await pushSupport(frontDoor, others)).toBe(PushSupport.NOT_SET_UP);
    expect(await subscribeToPush(frontDoor, only)).toEqual({
      outcome: "subscribed",
      pushAddress,
    });
    expect(await currentPushAddress(frontDoor)).toBe(pushAddress);
  });

  it.each([AN_IPHONE, A_MAC])(
    "is nothing in an app that can't ask for them",
    async (app) => {
      const old = { ...app, shellFeatures: [] };
      await subscribeToPush(app, anOffering());

      expect(await pushSupport(old, anOffering())).toBe(
        PushSupport.OUTDATED_APP,
      );
      expect(await currentPushAddress(old)).toBeUndefined();
      onNotificationOpened(old, vi.fn())();
      expect(mac.onNotificationClick).not.toHaveBeenCalled();
      expect(listening()).toBe(0);
    },
  );

  it.each([AN_ANDROID, A_MAC])(
    "is not looked for in an app before they were turned on in it",
    async (app) => {
      stubPhonePush({ permission: "granted" });

      expect(await currentPushAddress(app)).toBeUndefined();
      expect(PushNotifications.register).not.toHaveBeenCalled();
      expect(mac.pushToken).not.toHaveBeenCalled();
    },
  );
});

describe("subscribing", () => {
  it("is not allowed if the user says no", async () => {
    stubPhonePush({ answer: "denied" });

    expect(await subscribeToPush(AN_IPHONE, anOffering())).toEqual({
      outcome: "not-allowed",
    });
  });

  it("fails with the device, and logs why", async () => {
    const logged = vi.spyOn(console, "error").mockImplementation(() => {});
    mac.pushToken.mockRejectedValue(new Error("No entitlement"));

    expect(await subscribeToPush(A_MAC, anOffering())).toEqual({
      outcome: "failed",
    });
    expect(logged).toHaveBeenCalled();
  });

  it("fails in something that only says that it is the desktop app", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    delete window.octoponDesktop;

    expect(await subscribeToPush(A_MAC, anOffering())).toEqual({
      outcome: "failed",
    });
    expect(() => onNotificationOpened(A_MAC, vi.fn())()).not.toThrow();
  });
});

describe("opening a notification", () => {
  it("is told by the service worker in a browser", () => {
    const { serviceWorker } = stubBrowserPush();

    onNotificationOpened(A_BROWSER, vi.fn())();

    expect(serviceWorker.addEventListener).toHaveBeenCalled();
    expect(serviceWorker.removeEventListener).toHaveBeenCalled();
  });

  it("is told by the phone in the mobile app", async () => {
    const stop = onNotificationOpened(AN_IPHONE, vi.fn());

    await vi.waitFor(() => expect(listening()).toBe(1));
    stop();
    await vi.waitFor(() => expect(listening()).toBe(0));
  });

  it("is told by the desktop app in it", () => {
    const stop = vi.fn();
    mac.onNotificationClick.mockReturnValue(stop);
    const onOpened = vi.fn();

    expect(onNotificationOpened(A_MAC, onOpened)).toBe(stop);
    expect(mac.onNotificationClick).toHaveBeenCalledWith(onOpened);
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
