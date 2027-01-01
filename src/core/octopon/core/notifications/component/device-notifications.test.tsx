import {
  type DeviceNotifications as DeviceNotificationsData,
  PushAnswer,
} from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { useLoaderData } from "react-router";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import {
  DeviceNotifications,
  isNotified,
} from "#/core/notifications/component/device-notifications";
import {
  PUSH_ADDRESS,
  stubBrowserPush,
} from "#/core/notifications/testing/browser-push";
import { anOffering } from "#/core/notifications/testing/phone-push";
import { renderRoute, renderWithProviders } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";
import { signedInPage } from "#/core/testing/signed-in-page";

const OFFERING = anOffering();
const PATH = "/app/account/devices/1";
const ON = { device_ref_id: "1", is_on: true, is_connected: true };

beforeEach(() => {
  stubBrowserPush();
});

afterEach(() => {
  vi.unstubAllGlobals();
});

function show(
  options: {
    notifications?: DeviceNotificationsData;
    isCurrent?: boolean;
    answer?: unknown;
  } = {},
) {
  const posts = recordPosts(options.answer);
  const thisDevice = recordPosts();
  const { user } = renderWithProviders(
    <DeviceNotifications
      action={PATH}
      notifications={options.notifications}
      isCurrent={options.isCurrent ?? false}
      offering={OFFERING}
      inputsEnabled
    />,
    {
      path: "/app/account",
      wrapper: signedInPage(),
      routes: [
        { path: PATH, action: posts.action },
        { path: "/app/devices/notifications", action: thisDevice.action },
      ],
    },
  );
  return { posts, thisDevice, user };
}

const isOn = () =>
  screen.getByRole("switch", { name: "Notifications on this device" });
const sendTest = () => screen.queryByRole("button", { name: "Send a test" });

it("a device gets notifications when they are on and can reach it", () => {
  expect(isNotified(ON)).toBe(true);
  expect(isNotified({ ...ON, is_on: false })).toBe(false);
  expect(isNotified({ ...ON, is_connected: false })).toBe(false);
});

describe("the notifications of a device", () => {
  it("are turned on from the device itself, which says where to send them", async () => {
    const { posts, thisDevice, user } = show({ isCurrent: true });
    expect(isOn()).not.toBeChecked();
    expect(sendTest()).toBeNull();
    await expect.poll(isOn).toBeEnabled();

    await user.click(isOn());

    await expect
      .poll(() => thisDevice.last())
      .toMatchObject({ intent: "turn-on", pushAddress: PUSH_ADDRESS });
    expect(posts.all).toHaveLength(0);
  });

  it("stay off when the browser is told not to", async () => {
    stubBrowserPush({ answer: "denied" });
    const { user } = show({ isCurrent: true });
    await expect.poll(isOn).toBeEnabled();

    await user.click(isOn());

    expect(await screen.findByText(/was not allowed/u)).toBeInTheDocument();
    expect(await screen.findByText(/are blocked/u)).toBeInTheDocument();
    expect(isOn()).not.toBeChecked();
    expect(isOn()).toBeDisabled();
  });

  it("are off on this device while nothing can reach it", () => {
    show({ isCurrent: true, notifications: { ...ON, is_connected: false } });

    expect(isOn()).not.toBeChecked();
    expect(sendTest()).toBeNull();
  });

  it.each([true, false])(
    "are switched off as a row, being this device or not: %s",
    async (isCurrent) => {
      const { posts, user } = show({ isCurrent, notifications: ON });
      expect(isOn()).toBeChecked();

      await user.click(isOn());

      await expect
        .poll(() => posts.last())
        .toEqual({ intent: "row", row: "notifications", isOn: "false" });
      expect(isOn()).not.toBeChecked();
    },
  );

  it("are switched on again from another device", async () => {
    const { posts, user } = show({ notifications: { ...ON, is_on: false } });
    expect(sendTest()).toBeNull();

    await user.click(isOn());

    await expect.poll(() => posts.last()?.isOn).toBe("true");
  });

  it("can't be turned on from elsewhere first", () => {
    show();

    expect(screen.getByText(/open this page there/u)).toBeInTheDocument();
    expect(isOn()).toBeDisabled();
  });
});

describe("a test", () => {
  it.each([
    [PushAnswer.SENT, /^Sent/u],
    [PushAnswer.TRY_AGAIN, /could not be sent/u],
  ])("is sent with a click, and says when it is %s", async (answer, says) => {
    const { posts, user } = show({
      notifications: ON,
      answer: { theType: "no-error-some-data", data: { answer } },
    });

    await user.click(sendTest()!);

    expect(await screen.findByText(says)).toBeInTheDocument();
    expect(posts.all).toEqual([{ intent: "send-test" }]);
  });

  it("says why it was refused", async () => {
    const { user } = show({
      notifications: ON,
      answer: {
        theType: "some-error-no-data",
        globalError: "They are off",
        fieldErrors: {},
      },
    });

    await user.click(sendTest()!);

    expect(await screen.findByText("They are off")).toBeInTheDocument();
  });

  it("says so when it finds the device gone", async () => {
    let isConnected = true;
    const { user } = renderRoute(
      {
        default: function Page() {
          return (
            <DeviceNotifications
              action={PATH}
              notifications={{ ...ON, is_connected: useLoaderData<boolean>() }}
              isCurrent={false}
              offering={OFFERING}
              inputsEnabled
            />
          );
        },
      },
      {
        path: PATH,
        wrapper: signedInPage(),
        // As the page does, it loads again after the test, and finds it gone.
        loader: () => isConnected,
        action: () => {
          isConnected = false;
          return {
            theType: "no-error-some-data",
            data: { answer: PushAnswer.DEVICE_GONE },
          };
        },
      },
    );

    await user.click(
      await screen.findByRole("button", { name: "Send a test" }),
    );

    expect(await screen.findByText(/no longer takes/u)).toBeInTheDocument();
    expect(screen.getByText(/gets none for now/u)).toBeInTheDocument();
    expect(sendTest()).toBeNull();
    // It is still on, for when it is back.
    expect(isOn()).toBeChecked();
  });
});
