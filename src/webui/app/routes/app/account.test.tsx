import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { actionArgs, loaderArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  recordPosts,
} from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { ColorScheme, UserAuthMethod, UserRole } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/account";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("~/routes/app/lifecycle/logout.server", () => ({
  logoutAndRedirect: () => Promise.resolve("signed out"),
}));

const PATH = "/app/account";
const KEEP = { should_change: false };
const ACCOUNT = {
  user: {
    ref_id: "1",
    name: "Ada",
    email_address: "ada@example.com",
    timezone: "Europe/London",
    role: UserRole.STANDARD as UserRole,
    auth_sign_up_method: UserAuthMethod.LOCAL,
  },
  auth_methods: [UserAuthMethod.LOCAL, UserAuthMethod.GOOGLE],
  web_ui_settings: {
    color_scheme: ColorScheme.SYSTEM,
    use_expanded_rail: false,
  },
  organisations_that_go: [] as { name: string }[],
  organisations_without_owner: [] as { name: string }[],
};

describe("opening the account", () => {
  it("loads who they are and how things look for them", async () => {
    const { web_ui_settings, ...user } = ACCOUNT;
    apiClient.useCase.loadUser.mockResolvedValue(user as never);
    apiClient.useCase.loadWebUiSettings.mockResolvedValue({
      web_ui_settings,
    } as never);

    expect(await page.loader(loaderArgs(PATH))).toEqual(ACCOUNT);
  });

  it("fails as the server does", async () => {
    apiClient.useCase.loadUser.mockRejectedValue(makeApiError(500));
    apiClient.useCase.loadWebUiSettings.mockResolvedValue({} as never);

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
      globalError: "There are others in Looms",
    });
  });
});

describe("the account, shown", () => {
  function show(options: Partial<typeof ACCOUNT> = {}, answer?: unknown) {
    const posts = recordPosts(answer);
    const rendered = renderRoute(page, {
      path: PATH,
      loaderData: { ...ACCOUNT, ...options },
      action: posts.action,
      wrapper: signedInPage(),
    });
    return { ...rendered, posts };
  }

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

  it("says how they signed up, and how they sign in", async () => {
    show();

    expect(await screen.findByLabelText("Signed up with")).toHaveValue(
      "Email and password",
    );
    expect(screen.getByLabelText("Signs in with")).toHaveValue(
      "Email and password, Google",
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
