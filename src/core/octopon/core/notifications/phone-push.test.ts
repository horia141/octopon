import { PushChannel } from "@octopon/webapi-client";
import { afterEach, describe, expect, it, vi } from "vitest";

import {
  currentPhonePushAddress,
  onPhonePushTap,
  phonePushSupport,
  subscribeToPhonePush,
} from "#/core/notifications/phone-push";
import { PushSupport } from "#/core/notifications/push-support";
import {
  A_DEVICE_TOKEN,
  listening,
  PushNotifications,
  stubPhonePush,
  tapNotification,
} from "#/core/notifications/testing/phone-push";

vi.mock(
  "@capacitor/push-notifications",
  () => import("#/core/notifications/testing/phone-push"),
);

const { APPLE, FIREBASE } = PushChannel;

afterEach(() => {
  vi.clearAllMocks();
  vi.useRealTimers();
});

describe("whether a phone lets the app have notifications", () => {
  it.each(["granted", "prompt", "prompt-with-rationale"] as const)(
    "is so when the permission is %s",
    async (permission) => {
      stubPhonePush({ permission });

      expect(await phonePushSupport()).toBe(PushSupport.READY);
    },
  );

  it("is not once the user said no", async () => {
    stubPhonePush({ permission: "denied" });

    expect(await phonePushSupport()).toBe(PushSupport.BLOCKED_IN_APP);
  });
});

describe("subscribing on a phone", () => {
  it("gives the address of an iPhone", async () => {
    stubPhonePush();

    expect(await subscribeToPhonePush(APPLE)).toBe(`apple ${A_DEVICE_TOKEN}`);
    expect(PushNotifications.createChannel).not.toHaveBeenCalled();
    expect(listening()).toBe(0);
  });

  it("gives that of an Android phone, which has them under a name", async () => {
    stubPhonePush();

    expect(await subscribeToPhonePush(FIREBASE)).toBe(
      `firebase ${A_DEVICE_TOKEN}`,
    );
    expect(PushNotifications.createChannel).toHaveBeenCalledWith(
      expect.objectContaining({ id: "notifications" }),
    );
  });

  it("registers nothing when the answer is no", async () => {
    stubPhonePush({ answer: "denied" });

    expect(await subscribeToPhonePush(APPLE)).toBeNull();
    expect(PushNotifications.register).not.toHaveBeenCalled();
  });

  it("fails with the phone, and listens no more", async () => {
    stubPhonePush({ says: "error" });

    await expect(subscribeToPhonePush(APPLE)).rejects.toThrow("No entitlement");
    expect(listening()).toBe(0);
  });

  it("does not wait for a phone that never answers", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    stubPhonePush({ says: "nothing" });

    const subscribed = expect(subscribeToPhonePush(APPLE)).rejects.toThrow(
      "did not answer",
    );
    await vi.waitFor(() =>
      expect(PushNotifications.register).toHaveBeenCalled(),
    );
    await vi.advanceTimersByTimeAsync(20_000);

    await subscribed;
  });
});

describe("the address of a phone", () => {
  it("is where the app gets its notifications", async () => {
    stubPhonePush({ permission: "granted" });

    expect(await currentPhonePushAddress(APPLE)).toBe(
      `apple ${A_DEVICE_TOKEN}`,
    );
    expect(PushNotifications.requestPermissions).not.toHaveBeenCalled();
  });

  it("is none once they were turned off in its settings", async () => {
    stubPhonePush({ permission: "denied" });

    expect(await currentPhonePushAddress(APPLE)).toBeUndefined();
  });
});

describe("tapping a notification on a phone", () => {
  it("tells what it opens, until it is stopped", async () => {
    stubPhonePush();
    const onTap = vi.fn();
    const stop = onPhonePushTap(onTap);
    await vi.waitFor(() => expect(listening()).toBe(1));

    tapNotification({ path: "/app/account" });
    tapNotification({ path: "/elsewhere" }, "dismiss");
    tapNotification(undefined);

    expect(onTap.mock.calls).toEqual([["/app/account"], [undefined]]);
    stop();
    await vi.waitFor(() => expect(listening()).toBe(0));
  });

  it("logs when it can't listen, and stops quietly", async () => {
    stubPhonePush();
    PushNotifications.addListener.mockRejectedValue(new Error("No plugin"));
    const logged = vi.spyOn(console, "error").mockImplementation(() => {});

    const stop = onPhonePushTap(vi.fn());

    await vi.waitFor(() => expect(logged).toHaveBeenCalled());
    stop();
  });
});
