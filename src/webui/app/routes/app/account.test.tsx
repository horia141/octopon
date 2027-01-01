import { SIGN_IN_PROBLEM_NAME } from "@octopon/core/infra/names";
import {
  loadNotifications,
  type Notifications,
} from "@octopon/core/notifications/notifications.server";
import { stubBrowserPush } from "@octopon/core/notifications/testing/browser-push";
import { anOffering } from "@octopon/core/notifications/testing/phone-push";
import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { type RenderOptions, renderRoute } from "@octopon/core/testing/render";
import { actionArgs, loaderArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  recordPosts,
} from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { WithGoogleApple } from "@octopon/core/testing/with-google-apple";
import { loadDeviceCookie } from "@octopon/core/users/sub/device/device-cookie.server";
import { aDevice } from "@octopon/core/users/sub/device/testing/device";
import { ColorScheme, UserAuthMethod, UserRole } from "@octopon/webapi-client";
import { screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { useOauthProviderButtonProps } from "~/logic/native-sign-in";
import * as page from "~/routes/app/account";
import { commitSession, getSession } from "~/sessions";

// Under the DOM the tests run in, a response hides its Set-Cookie: the
// cookies are checked where they are made.
vi.mock("~/sessions", async (importOriginal) => {
  const actual = await importOriginal<typeof import("~/sessions")>();
  return { ...actual, commitSession: vi.fn(actual.commitSession) };
});
vi.mock("@octopon/core/users/sub/device/device-cookie.server", () => ({
  loadDeviceCookie: vi.fn(async () => ({})),
}));
vi.mock("@octopon/core/notifications/notifications.server", () => ({
  loadNotifications: vi.fn(async () => null),
}));
vi.mock("~/logic/native-sign-in", () => ({
  useOauthProviderButtonProps: vi.fn(() => ({ disabled: false })),
}));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));
vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("~/routes/app/lifecycle/logout.server", () => ({
  logoutAndRedirect: () => Promise.resolve("signed out"),
}));

const PATH = "/app/account";
const KEEP = { should_change: false };
/** That of an instance that has them, where no device has them on. */
const NOTIFICATIONS: Notifications = { devices: [], ...anOffering() };
const ACCOUNT = {
  user: {
    ref_id: "1",
    name: "Ada",
    email_address: "ada@example.com",
    timezone: "Europe/London",
    role: UserRole.STANDARD as UserRole,
    auth_sign_up_method: UserAuthMethod.LOCAL,
  },
  auth_methods: [UserAuthMethod.LOCAL] as UserAuthMethod[],
  web_ui_settings: {
    color_scheme: ColorScheme.SYSTEM,
    use_expanded_rail: false,
  },
  devices: [aDevice()],
  currentDeviceId: aDevice().device_id as string | undefined,
  notifications: null as Notifications | null,
  organisations_that_go: [] as { name: string }[],
  organisations_without_owner: [] as { name: string }[],
  connectProblem: null as string | null,
};

describe("opening the account", () => {
  function serverHasIt(account = ACCOUNT) {
    const {
      web_ui_settings,
      devices,
      currentDeviceId,
      notifications,
      ...user
    } = account;
    apiClient.useCase.loadUser.mockResolvedValue(user as never);
    apiClient.useCase.loadWebUiSettings.mockResolvedValue({
      web_ui_settings,
    } as never);
    apiClient.useCase.findDevices.mockResolvedValue({ devices });
    vi.mocked(loadDeviceCookie).mockResolvedValueOnce({ id: currentDeviceId });
    vi.mocked(loadNotifications).mockResolvedValueOnce(notifications);
  }

  it("loads who they are and how things look for them", async () => {
    serverHasIt();

    expect(await page.loader(loaderArgs(PATH))).toMatchObject({
      data: ACCOUNT,
    });
    expect(commitSession).not.toHaveBeenCalled();
  });

  it("loads on which devices they get notifications", async () => {
    serverHasIt({ ...ACCOUNT, notifications: NOTIFICATIONS });

    expect(await page.loader(loaderArgs(PATH))).toMatchObject({
      data: { notifications: NOTIFICATIONS },
    });
  });

  it("says once why something could not be connected", async () => {
    serverHasIt();
    const session = await getSession();
    session.flash(SIGN_IN_PROBLEM_NAME, "Somebody else has it");
    const args = loaderArgs(PATH);
    vi.spyOn(args.request.headers, "get").mockReturnValue(
      await commitSession(session),
    );

    expect(await page.loader(args)).toMatchObject({
      data: { connectProblem: "Somebody else has it" },
    });
    const kept = vi.mocked(commitSession).mock.lastCall?.[0];
    expect(kept?.has(SIGN_IN_PROBLEM_NAME)).toBe(false);
  });

  it("fails as the server does", async () => {
    apiClient.useCase.loadUser.mockRejectedValue(makeApiError(500));
    apiClient.useCase.loadWebUiSettings.mockResolvedValue({} as never);
    apiClient.useCase.findDevices.mockResolvedValue({ devices: [] });

    await expect(page.loader(loaderArgs(PATH))).rejects.toMatchObject({
      status: 500,
    });
  });
});

describe("changing the account", () => {
  it.each([
    [
      { row: "name", name: "Ada L." },
      "updateUser",
      { name: { should_change: true, value: "Ada L." }, timezone: KEEP },
    ],
    [
      { row: "timezone", timezone: "Europe/Bucharest" },
      "updateUser",
      {
        name: KEEP,
        timezone: { should_change: true, value: "Europe/Bucharest" },
      },
    ],
    [
      { row: "color-scheme", colorScheme: "dark" },
      "updateWebUiSettings",
      {
        color_scheme: { should_change: true, value: ColorScheme.DARK },
        use_expanded_rail: KEEP,
      },
    ],
    [
      { row: "expanded-rail", useExpandedRail: "true" },
      "updateWebUiSettings",
      {
        color_scheme: KEEP,
        use_expanded_rail: { should_change: true, value: true },
      },
    ],
  ] as const)("saves only the row %j", async (row, useCase, change) => {
    apiClient.useCase[useCase].mockResolvedValue(undefined as never);

    const result = await page.action(
      actionArgs(PATH, { intent: "row", ...row }),
    );

    expect(apiClient.useCase[useCase]).toHaveBeenCalledWith(change);
    expect(result).toMatchObject({ theType: "no-error-no-data" });
  });

  it("takes a way to sign in off", async () => {
    apiClient.useCase.unlinkAuthMethod.mockResolvedValue(undefined as never);

    const result = await page.action(
      actionArgs(PATH, { intent: "unlink", authMethod: "google" }),
    );

    expect(apiClient.useCase.unlinkAuthMethod).toHaveBeenCalledWith({
      auth_method: UserAuthMethod.GOOGLE,
    });
    expect(result).toMatchObject({ theType: "no-error-no-data" });
  });

  it("closes it, and signs them out", async () => {
    apiClient.useCase.closeAccount.mockResolvedValue(undefined as never);

    const result = await page.action(
      actionArgs(PATH, { intent: "close-account" }),
    );

    expect(apiClient.useCase.closeAccount).toHaveBeenCalledOnce();
    expect(result).toBe("signed out");
  });

  it("says why it could not be closed", async () => {
    apiClient.useCase.closeAccount.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "There are others in Looms")),
    );

    expect(
      await page.action(actionArgs(PATH, { intent: "close-account" })),
    ).toMatchObject({
      theType: "some-error-no-data",
      intent: "close-account",
      globalError: "There are others in Looms",
    });
  });
});

describe("the account, shown", () => {
  function show(
    options: Partial<typeof ACCOUNT> = {},
    {
      answer,
      hasGoogleApple,
      routes,
    }: Partial<{
      answer: unknown;
      hasGoogleApple: boolean;
      routes: RenderOptions["routes"];
    }> = {},
  ) {
    const posts = recordPosts(answer);
    const SignedIn = signedInPage();
    const rendered = renderRoute(page, {
      path: PATH,
      loaderData: { ...ACCOUNT, ...options },
      action: posts.action,
      routes,
      wrapper: hasGoogleApple
        ? ({ children }) => (
            <WithGoogleApple>
              <SignedIn>{children}</SignedIn>
            </WithGoogleApple>
          )
        : SignedIn,
    });
    return { ...rendered, posts };
  }

  it("lists the devices that they use, and marks this one", async () => {
    show({
      devices: [
        aDevice(),
        aDevice({ ref_id: "2", device_id: "phone", name: "The phone" }),
      ],
    });

    expect(
      await screen.findByRole("link", { name: /Chrome on Windows.*This/u }),
    ).toHaveAttribute("href", "/app/account/devices/1");
    expect(
      screen.getByRole("link", { name: /The phone/u }),
    ).not.toHaveTextContent("This device");
  });

  it("has nothing about notifications on an instance without them", async () => {
    show();

    await screen.findByText("Devices");
    expect(screen.queryByText(/notifications/iu)).toBeNull();
  });

  it("offers to turn notifications on for this device", async () => {
    stubBrowserPush();
    show({ notifications: NOTIFICATIONS });

    expect(
      await screen.findByRole("button", { name: /Turn on notifications/u }),
    ).toBeEnabled();
    expect(screen.queryByText("Notifications on")).toBeNull();
    vi.unstubAllGlobals();
  });

  it("says that they are on for this device", async () => {
    const on = { device_ref_id: "1", is_on: true, is_connected: true };
    show({ notifications: { ...NOTIFICATIONS, devices: [on] } });

    expect(
      await screen.findByText("They are on for this device."),
    ).toBeInTheDocument();
    expect(screen.getByText("Notifications on")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Turn on/u })).toBeNull();
  });

  it("has the address to read, and saves a name when it is left", async () => {
    const { user, posts } = show();

    expect(
      await screen.findByRole("textbox", { name: "Email address" }),
    ).toHaveAttribute("readonly");
    await user.type(screen.getByRole("textbox", { name: "Name" }), " L.");
    await user.tab();

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "row", row: "name", name: "Ada L." });
  });

  async function way(name: string) {
    return within(await screen.findByRole("group", { name }));
  }

  it("says how they signed up, and lets them change their password", async () => {
    show();

    expect(await screen.findByLabelText("Signed up with")).toHaveValue(
      "Email and password",
    );
    const password = await way("Email and password");
    expect(
      password.getByRole("link", { name: "Change password" }),
    ).toHaveAttribute("href", "/app/account/password");
    // It is all that they have, and all that there is on this instance.
    expect(password.queryByRole("button")).toBeNull();
    expect(screen.queryByRole("group", { name: "Google" })).toBeNull();
    expect(screen.queryByRole("group", { name: "Apple" })).toBeNull();
  });

  it("lets them add what they do not have", async () => {
    show({ auth_methods: [UserAuthMethod.GOOGLE] }, { hasGoogleApple: true });

    expect(
      (await way("Email and password")).getByRole("link", {
        name: "Add a password",
      }),
    ).toHaveAttribute("href", "/app/account/password");
    expect(
      (await way("Apple")).getByRole("link", { name: "Connect" }),
    ).toHaveAttribute("href", "/app/lifecycle/link/apple/prepare");
    // The last one stays.
    const google = await way("Google");
    expect(google.getByText("Connected")).toBeVisible();
    expect(google.queryByRole("link")).toBeNull();
    expect(google.queryByRole("button")).toBeNull();
  });

  describe("where the phone asks", () => {
    const WAYS = { auth_methods: [UserAuthMethod.LOCAL] };

    it.each([
      ["Google", "google"],
      ["Apple", "apple"],
    ])("connects what it gave for %s", async (name, provider) => {
      vi.mocked(useOauthProviderButtonProps).mockReturnValue({
        disabled: false,
        nativeSignIn: {
          signInWithGoogle: async () => ({ code: "google", userJson: null }),
          signInWithApple: async () => ({ code: "apple", userJson: null }),
        },
      });
      const connects = recordPosts();
      const { user } = show(WAYS, {
        hasGoogleApple: true,
        routes: [
          {
            path: `/app/lifecycle/link/${provider}/native`,
            action: connects.action,
            Component: () => "Connected",
          },
        ],
      });

      await user.click(
        (await way(name)).getByRole("button", { name: "Connect" }),
      );

      expect(await screen.findByText("Connected")).toBeInTheDocument();
      expect(connects.all).toEqual([{ code: provider }]);
    });

    it("only takes Apple off where the phone has nothing for it", async () => {
      vi.spyOn(console, "error").mockImplementation(() => {});
      vi.mocked(useOauthProviderButtonProps).mockReturnValue({
        disabled: false,
        nativeSignIn: {
          signInWithGoogle: () => Promise.reject(new Error("No such client")),
          signInWithApple: null,
        },
      });
      const { user, unmount } = show(WAYS, { hasGoogleApple: true });

      await user.click(
        (await way("Google")).getByRole("button", { name: "Connect" }),
      );
      expect(await screen.findByRole("alert")).toHaveTextContent(
        "Could not connect it. Please try again.",
      );
      expect(screen.queryByRole("group", { name: "Apple" })).toBeNull();
      unmount();

      show(
        { auth_methods: [UserAuthMethod.LOCAL, UserAuthMethod.APPLE] },
        { hasGoogleApple: true },
      );
      expect(
        (await way("Apple")).getByRole("button", { name: "Disconnect" }),
      ).toBeEnabled();
    });

    it("connects nothing in an app that cannot ask", async () => {
      vi.mocked(useOauthProviderButtonProps).mockReturnValue({
        disabled: true,
      });
      show(WAYS, { hasGoogleApple: true });

      expect((await way("Google")).getByText("Connect")).toHaveAttribute(
        "aria-disabled",
        "true",
      );
    });
  });

  it.each([
    [
      "Google",
      "Disconnect",
      UserAuthMethod.GOOGLE,
      "What is left to sign in with: Email and password.",
    ],
    [
      "Email and password",
      "Remove",
      UserAuthMethod.LOCAL,
      "What is left to sign in with: Google. Your recovery token stops working too.",
    ],
  ])(
    "takes %s off after asking, also where Google is off",
    async (name, button, authMethod, says) => {
      const { user, posts } = show({
        auth_methods: [UserAuthMethod.LOCAL, UserAuthMethod.GOOGLE],
      });

      await user.click((await way(name)).getByRole("button", { name: button }));
      const dialog = screen.getByRole("dialog");
      expect(dialog).toHaveTextContent(says);
      await user.click(
        within(dialog).getByRole("button", { name: new RegExp(button, "u") }),
      );

      await expect
        .poll(() => posts.last())
        .toEqual({ intent: "unlink", authMethod });
    },
  );

  it("keeps them all if they change their mind", async () => {
    const { user, posts } = show({
      auth_methods: [UserAuthMethod.LOCAL, UserAuthMethod.APPLE],
    });

    await user.click(
      (await way("Apple")).getByRole("button", { name: "Disconnect" }),
    );
    await user.click(screen.getByRole("button", { name: /Cancel/u }));

    await expect.poll(() => screen.queryByRole("dialog")).toBeNull();
    expect(posts.all).toEqual([]);
  });

  it("says why something could not be connected", async () => {
    show({ connectProblem: "Somebody else has it" });

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Somebody else has it",
    );
  });

  it("saves the timezone that is picked", async () => {
    const { user, posts } = show();

    const box = await screen.findByRole("combobox", { name: "Timezone" });
    await user.clear(box);
    await user.type(box, "Buchar");
    await user.click(
      await screen.findByRole("option", { name: "Europe/Bucharest" }),
    );

    await expect
      .poll(() => posts.last())
      .toEqual({
        intent: "row",
        row: "timezone",
        timezone: "Europe/Bucharest",
      });
  });

  it("saves the colors that are picked", async () => {
    const { user, posts } = show();

    await user.click(await screen.findByRole("combobox", { name: "Colors" }));
    await user.click(screen.getByRole("option", { name: "Dark" }));

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "row", row: "color-scheme", colorScheme: "dark" });
  });

  it("saves the width of the menu", async () => {
    const { user, posts } = show();

    await user.click(
      await screen.findByRole("switch", { name: /Show words/u }),
    );

    await expect
      .poll(() => posts.last())
      .toEqual({
        intent: "row",
        row: "expanded-rail",
        useExpandedRail: "true",
      });
  });

  it("closes after asking, and says what goes with it", async () => {
    const { user, posts } = show({
      organisations_that_go: [{ name: "Looms" }, { name: "Engines" }],
    });

    expect(
      await screen.findByText(/go with your account: Looms, Engines\./u),
    ).toBeVisible();
    await user.click(
      screen.getByRole("button", { name: "Close the account…" }),
    );
    expect(screen.getByRole("dialog")).toHaveTextContent(
      "nobody can sign up with ada@example.com again. Looms, Engines and the apps there are gone too.",
    );
    await user.click(screen.getByRole("button", { name: /Close it/u }));

    await expect.poll(() => posts.last()).toEqual({ intent: "close-account" });
  });

  it("says no more than there is to say when nothing goes with it", async () => {
    const { user, posts } = show();

    expect(await screen.findByText(/^You leave/u)).toHaveTextContent(
      /^You leave the organisations that you are in\.$/u,
    );
    await user.click(
      screen.getByRole("button", { name: "Close the account…" }),
    );
    expect(screen.getByRole("dialog")).not.toHaveTextContent("gone too");
    await user.click(screen.getByRole("button", { name: /Cancel/u }));

    await expect.poll(() => screen.queryByRole("dialog")).toBeNull();
    expect(posts.all).toEqual([]);
  });

  it("says why it cannot be closed, instead of offering it", async () => {
    show({
      organisations_that_go: [{ name: "Engines" }],
      organisations_without_owner: [{ name: "Looms" }],
    });

    expect(await screen.findByText(/the only owner in Looms/u)).toBeVisible();
    expect(
      screen.queryByRole("button", { name: "Close the account…" }),
    ).toBeNull();
  });

  it("does not offer it to an admin either", async () => {
    show({ user: { ...ACCOUNT.user, role: UserRole.ADMIN } });

    expect(
      await screen.findByText(/an admin cannot close their account/u),
    ).toBeVisible();
    expect(
      screen.queryByRole("button", { name: "Close the account…" }),
    ).toBeNull();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening your account.",
  });
});
