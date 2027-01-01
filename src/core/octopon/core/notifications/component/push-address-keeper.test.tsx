import { afterEach, describe, expect, it, vi } from "vitest";

import { PushAddressKeeper } from "#/core/notifications/component/push-address-keeper";
import {
  PUSH_ADDRESS,
  stubBrowserPush,
} from "#/core/notifications/testing/browser-push";
import { pushAddressMark } from "#/core/notifications/web-push";
import { renderWithProviders } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";
import { WithNotifications } from "#/core/testing/with-notifications";

afterEach(() => {
  vi.unstubAllGlobals();
});

const SUBSCRIBED = { permission: "granted", subscribed: true } as const;

function open(lastMark?: string, wrapper?: typeof WithNotifications) {
  const posts = recordPosts();
  const { unmount } = renderWithProviders(
    <PushAddressKeeper userRefId="7" lastMark={lastMark} />,
    {
      wrapper,
      routes: [{ path: "/app/devices/notifications", action: posts.action }],
    },
  );
  return { posts, unmount };
}

// Long enough for the checks that it does to be over.
const settle = () => new Promise((resolve) => setTimeout(resolve, 50));

describe("PushAddressKeeper", () => {
  it.each([
    ["was never told of", undefined],
    ["was told of for somebody else", "another mark"],
  ])("tells of an address that the server %s", async (_what, lastMark) => {
    stubBrowserPush(SUBSCRIBED);
    const { posts } = open(lastMark, WithNotifications);

    await expect
      .poll(() => posts.all)
      .toEqual([
        {
          intent: "reconnect",
          pushAddress: PUSH_ADDRESS,
          mark: pushAddressMark("7", PUSH_ADDRESS),
        },
      ]);
  });

  it("is quiet when nothing changed", async () => {
    const { serviceWorker } = stubBrowserPush(SUBSCRIBED);
    const { posts } = open(
      pushAddressMark("7", PUSH_ADDRESS),
      WithNotifications,
    );

    await settle();
    expect(serviceWorker.getRegistration).toHaveBeenCalled();
    expect(posts.all).toHaveLength(0);
  });

  it("is quiet in a browser that gets none", async () => {
    stubBrowserPush();
    const { posts } = open(undefined, WithNotifications);

    await settle();
    expect(posts.all).toHaveLength(0);
  });

  it("is quiet on an instance that sends none", async () => {
    const { serviceWorker } = stubBrowserPush(SUBSCRIBED);
    const { posts } = open();

    await settle();
    expect(serviceWorker.getRegistration).not.toHaveBeenCalled();
    expect(posts.all).toHaveLength(0);
  });

  it("says nothing once the page is gone", async () => {
    stubBrowserPush(SUBSCRIBED);
    const { posts, unmount } = open(undefined, WithNotifications);

    unmount();

    await settle();
    expect(posts.all).toHaveLength(0);
  });

  it("logs what the browser throws, and leaves the page alone", async () => {
    const { serviceWorker } = stubBrowserPush({ permission: "granted" });
    serviceWorker.getRegistration.mockRejectedValue(new Error("No"));
    const logged = vi.spyOn(console, "error").mockImplementation(() => {});
    open(undefined, WithNotifications);

    await expect.poll(() => logged.mock.calls.length).toBe(1);
  });
});
