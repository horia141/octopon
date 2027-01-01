import { PushChannel } from "@octopon/webapi-client";
import { fireEvent, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { FrontDoorInfoContext } from "#/core/infra/frontdoor-info-context";
import { TurnOnNotifications } from "#/core/notifications/component/turn-on-notifications";
import { pushAddressMark } from "#/core/notifications/push";
import {
  PUSH_ADDRESS,
  stubBrowserPush,
  stubNoBrowserPush,
} from "#/core/notifications/testing/browser-push";
import {
  anApp,
  anOffering,
  PushNotifications,
  stubPhonePush,
} from "#/core/notifications/testing/phone-push";
import { renderWithProviders } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";
import { signedInPage } from "#/core/testing/signed-in-page";

vi.mock(
  "@capacitor/push-notifications",
  () => import("#/core/notifications/testing/phone-push"),
);

const OFFERING = anOffering();

afterEach(() => {
  vi.unstubAllGlobals();
});

function show(answer?: unknown) {
  const posts = recordPosts(answer);
  const { user } = renderWithProviders(
    <TurnOnNotifications offering={OFFERING} inputsEnabled />,
    {
      wrapper: signedInPage(),
      routes: [{ path: "/app/devices/notifications", action: posts.action }],
    },
  );
  const turnOn = async () =>
    user.click(await screen.findByRole("button", { name: /Turn on/u }));
  return { posts, turnOn };
}

describe("turning notifications on for this device", () => {
  it("subscribes the browser, and says where to push to", async () => {
    stubBrowserPush();
    const { posts, turnOn } = show();

    await turnOn();

    await expect
      .poll(() => posts.all)
      .toEqual([
        {
          intent: "turn-on",
          pushAddress: PUSH_ADDRESS,
          mark: pushAddressMark("1", PUSH_ADDRESS),
        },
      ]);
  });

  it.each([
    ["with a message", { globalError: "Not here", fieldErrors: {} }],
    [
      "about the address",
      { globalError: null, fieldErrors: { a: "Not here" } },
    ],
  ])("says what was refused %s", async (_how, refused) => {
    stubBrowserPush();
    const { turnOn } = show({ theType: "some-error-no-data", ...refused });

    await turnOn();

    expect(await screen.findByText("Not here")).toBeInTheDocument();
    expect(screen.getByRole("button")).toBeEnabled();
  });

  it("can be tried again after the question of the browser was closed", async () => {
    stubBrowserPush({ answer: "default" });
    const { posts, turnOn } = show();

    await turnOn();

    expect(await screen.findByText(/was not allowed/u)).toBeInTheDocument();
    expect(screen.getByRole("button")).toBeEnabled();
    expect(posts.all).toHaveLength(0);
  });

  it.each([
    ["an older app", { shellFeatures: [] }, OFFERING, /^This version of/u],
    [
      "a phone that the instance has no keys for",
      {},
      anOffering({ channels: [PushChannel.WEB_PUSH] }),
      /is not set up to send notifications here/u,
    ],
    ["a phone that they are blocked on", {}, OFFERING, /are turned off on/u],
  ])("says why not on %s", async (_what, app, offering, why) => {
    stubPhonePush({ permission: "denied" });
    const frontDoor = anApp(app);
    renderWithProviders(
      <FrontDoorInfoContext.Provider value={frontDoor}>
        <TurnOnNotifications offering={offering} inputsEnabled />
      </FrontDoorInfoContext.Provider>,
      { wrapper: signedInPage() },
    );

    expect(await screen.findByText(why)).toBeInTheDocument();
    expect(screen.queryByRole("button")).toBeNull();
  });

  it("offers nothing when the device does not say", async () => {
    const logged = vi.spyOn(console, "error").mockImplementation(() => {});
    stubPhonePush();
    PushNotifications.checkPermissions.mockRejectedValue(new Error("No"));
    const frontDoor = anApp();
    renderWithProviders(
      <FrontDoorInfoContext.Provider value={frontDoor}>
        <TurnOnNotifications offering={OFFERING} inputsEnabled />
      </FrontDoorInfoContext.Provider>,
      { wrapper: signedInPage() },
    );

    await expect.poll(() => logged.mock.calls.length).toBe(1);
    expect(screen.queryByRole("button")).toBeNull();
  });

  it("says how to take a no back, and notices when that is done", async () => {
    stubBrowserPush({ answer: "denied" });
    const { turnOn } = show();

    await turnOn();

    expect(
      await screen.findByText(/are blocked in this browser/u),
    ).toBeInTheDocument();
    expect(screen.queryByRole("button")).toBeNull();

    stubBrowserPush({ permission: "granted" });
    fireEvent(document, new Event("visibilitychange"));

    expect(await screen.findByRole("button")).toBeEnabled();
  });

  it("says when the browser fails", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    const { serviceWorker } = stubBrowserPush();
    serviceWorker.register.mockRejectedValue(new Error("No"));
    const { turnOn } = show();

    await turnOn();

    expect(
      await screen.findByText(/could not be turned on/u),
    ).toBeInTheDocument();
  });

  it("is not offered in a browser that can't", async () => {
    stubNoBrowserPush();
    show();

    expect(
      await screen.findByText(/can't show notifications in this browser/u),
    ).toBeInTheDocument();
    expect(screen.queryByRole("button")).toBeNull();
  });
});
