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
} from "@octopon/core/testing/route-page";
import { screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/signed-in";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

const PATH = "/app";
const ADA = { name: "Ada", email_address: "ada@example.com" };

describe("being signed in", () => {
  it("knows who it is, and how wide they left the menu", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { ...ADA, verified: true },
    } as never);

    expect(await page.loader(loaderArgs(PATH))).toEqual({
      user: ADA,
      expandedRail: false,
    });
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
      loaderData: { user: ADA, expandedRail: false },
      ...options,
    });
  }

  it("has a menu, with who is signed in at its bottom", async () => {
    const { user } = show();

    const menu = await screen.findByRole("navigation", { name: "Main" });
    await user.click(within(menu).getByRole("button", { name: "Account" }));

    expect(screen.getByText("ada@example.com")).toBeInTheDocument();
    expect(
      screen.getByRole("menuitem", { name: "Sign out" }),
    ).toBeInTheDocument();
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
    const { user } = show();

    await user.click(
      await screen.findByRole("button", { name: "Expand menu" }),
    );

    expect(screen.getByText("Account")).toBeInTheDocument();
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
