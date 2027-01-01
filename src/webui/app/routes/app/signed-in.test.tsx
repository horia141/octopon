import {
  PUSH_ADDRESS,
  stubBrowserPush,
} from "@octopon/core/notifications/testing/browser-push";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { OnAPhone } from "@octopon/core/testing/on-a-phone";
import {
  type RenderRouteOptions,
  renderRoute,
} from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  locationOf,
  recordPosts,
} from "@octopon/core/testing/route-page";
import { WithNotifications } from "@octopon/core/testing/with-notifications";
import { loadDeviceCookie } from "@octopon/core/users/sub/device/device-cookie.server";
import { registerDevice } from "@octopon/core/users/sub/device/register-device.server";
import { loadLastOrganisation } from "@octopon/core/users/sub/organisation/last-organisation.server";
import { OrganisationRole, UserRole } from "@octopon/webapi-client";
import { screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/signed-in";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
// A request in the DOM that the tests run in has no cookies: they are checked
// where they are made.
vi.mock(
  "@octopon/core/users/sub/organisation/last-organisation.server",
  () => ({ loadLastOrganisation: vi.fn(async () => null) }),
);
vi.mock("@octopon/core/users/sub/device/device-cookie.server", () => ({
  loadDeviceCookie: vi.fn(async () => ({})),
}));
vi.mock("@octopon/core/users/sub/device/register-device.server", () => ({
  registerDevice: vi.fn(async () => null),
}));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

const PATH = "/app";
const ADA = {
  ref_id: "1",
  name: "Ada",
  email_address: "ada@example.com",
  timezone: "Europe/London",
  role: UserRole.STANDARD,
};
const ENGINES = {
  ref_id: "12",
  name: "Analytical Engines",
  role: OrganisationRole.OWNER,
};
const LOOMS = { ref_id: "13", name: "Looms", role: OrganisationRole.MEMBER };

describe("being signed in", () => {
  function signedIn() {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { ...ADA, verified: true },
    } as never);
  }

  it("knows who it is, and where they were", async () => {
    signedIn();
    apiClient.useCase.findOrganisations.mockResolvedValue({
      entries: [{ organisation: ENGINES, role: ENGINES.role }],
    } as never);
    vi.mocked(loadLastOrganisation).mockResolvedValueOnce("12");
    vi.mocked(loadDeviceCookie).mockResolvedValueOnce({ pushed: "mark" });

    expect(await page.loader(loaderArgs(PATH))).toMatchObject({
      data: {
        user: ADA,
        organisations: [ENGINES],
        lastOrganisationId: "12",
        pushMark: "mark",
      },
      init: null,
    });
  });

  it("registers the device that they are on, and keeps what it is told", async () => {
    signedIn();
    apiClient.useCase.findOrganisations.mockResolvedValue({ entries: [] });
    vi.mocked(registerDevice).mockResolvedValueOnce("device=1");
    const args = loaderArgs(PATH);

    const { init } = (await page.loader(args))!;

    expect(registerDevice).toHaveBeenCalledWith(
      args.request,
      apiClient,
      expect.objectContaining(ADA),
      true,
    );
    expect(init?.headers).toEqual({ "Set-Cookie": "device=1" });
  });

  it("does not go on without knowing where they can go", async () => {
    signedIn();
    apiClient.useCase.findOrganisations.mockRejectedValue(new Error("a bug"));

    await expect(page.loader(loaderArgs(PATH))).rejects.toThrow("a bug");
  });

  it("sends whoever no longer is to sign in again", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({ user: null });

    const thrown = await page.loader(loaderArgs(PATH)).catch((it) => it);

    expect(locationOf(thrown)).toBe("/app/lifecycle/login/local/login");
  });

  it("sends whoever has to verify their address to do that first", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { verified: false },
    } as never);

    const thrown = await page.loader(loaderArgs(PATH)).catch((it) => it);

    expect(locationOf(thrown)).toBe("/app/lifecycle/email-verification/verify");
  });
});

describe("what is around a page", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  function show(options: Partial<RenderRouteOptions> = {}) {
    return renderRoute(page, {
      path: PATH,
      loaderData: {
        user: ADA,
        organisations: [ENGINES, LOOMS],
        lastOrganisationId: "13",
      },
      ...options,
    });
  }

  it("says where the device gets its notifications when that is new", async () => {
    stubBrowserPush({ permission: "granted", subscribed: true });
    const posts = recordPosts();
    show({
      wrapper: WithNotifications,
      routes: [{ path: "/app/devices/notifications", action: posts.action }],
    });

    await expect
      .poll(() => posts.last())
      .toMatchObject({ intent: "reconnect", pushAddress: PUSH_ADDRESS });
    vi.unstubAllGlobals();
  });

  it("has a menu, with who is signed in at its bottom", async () => {
    const { user } = show();

    const menu = await screen.findByRole("navigation", { name: "Main" });
    await user.click(within(menu).getByRole("button", { name: "Account" }));

    expect(screen.getByText("ada@example.com")).toBeInTheDocument();
    expect(screen.getByRole("menuitem", { name: "Account" })).toHaveAttribute(
      "href",
      "/app/account",
    );
    expect(
      screen.getByRole("menuitem", { name: "Sign out" }),
    ).toBeInTheDocument();
  });

  it("leads admins to the users of the instance, and nobody else", async () => {
    const { user, unmount } = show();
    await user.click(await screen.findByRole("button", { name: "Account" }));
    expect(screen.queryByRole("menuitem", { name: "Admin" })).toBeNull();
    unmount();

    show({
      loaderData: {
        user: { ...ADA, role: UserRole.ADMIN },
        organisations: [],
        lastOrganisationId: null,
      },
    });
    await user.click(await screen.findByRole("button", { name: "Account" }));
    expect(screen.getByRole("menuitem", { name: "Admin" })).toHaveAttribute(
      "href",
      "/app/admin",
    );
  });

  it("leads to the places of the organisation that they are in", async () => {
    show({ path: "/app/organisations/12/apps" });

    expect(
      await screen.findByRole("button", { name: "Analytical Engines" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Apps" })).toHaveAttribute(
      "href",
      "/app/organisations/12/apps",
    );
  });

  it("has the organisation itself next to the account, and not among them", async () => {
    const { user } = show({ path: "/app/organisations/12/apps" });

    const account = await screen.findByRole("button", { name: "Account" });
    expect(screen.queryByRole("link", { name: "Organisation" })).toBeNull();
    await user.click(account);

    expect(
      screen.getByRole("menuitem", { name: "Organisation" }),
    ).toHaveAttribute("href", "/app/organisations/12/about");
  });

  it("leads to those of the last one from a page that is in none", async () => {
    show();

    expect(
      await screen.findByRole("button", { name: "Looms" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Apps" })).toHaveAttribute(
      "href",
      "/app/organisations/13/apps",
    );
  });

  it("leads nowhere yet for somebody who is in no organisation", async () => {
    show({
      loaderData: {
        user: ADA,
        organisations: [],
        lastOrganisationId: null,
      },
    });

    await screen.findByRole("button", { name: "Account" });
    expect(screen.queryByRole("link", { name: "Apps" })).toBeNull();
  });

  it("makes the menu wide where there is room", async () => {
    vi.spyOn(window, "matchMedia").mockImplementation(
      (query) =>
        ({
          matches: true,
          media: query,
          addEventListener: () => {},
          removeEventListener: () => {},
        }) as unknown as MediaQueryList,
    );
    const { user } = show({
      // It does not wait for that to be saved.
      routes: [{ path: "/app/account", action: () => new Promise(() => {}) }],
    });

    await user.click(
      await screen.findByRole("button", { name: "Expand menu" }),
    );

    expect(await screen.findByText("Account")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Collapse menu" }),
    ).toBeInTheDocument();
  });

  it("has the menu in a drawer on a phone", async () => {
    const { user } = show({ wrapper: OnAPhone });

    expect(screen.queryByRole("navigation", { name: "Main" })).toBeNull();
    await user.click(
      await screen.findByRole("button", { name: "Open the menu" }),
    );
    const drawer = await screen.findByRole("dialog", { name: "Main" });
    expect(within(drawer).getByText("Account")).toBeInTheDocument();

    await user.keyboard("{Escape}");
    await expect
      .poll(() => screen.queryByRole("dialog", { name: "Main" }))
      .toBeNull();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with this page.",
  });
});
