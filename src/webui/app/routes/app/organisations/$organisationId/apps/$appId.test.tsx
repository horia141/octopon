import { SOME_TEMPLATES } from "@octopon/core/apps/sub/template/testing/template";
import { aQuickEdit } from "@octopon/core/builder/sub/quick_edit/testing/quick-edit";
import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { actionArgs, loaderArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  locationOf,
  recordPosts,
} from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import {
  AppStatus,
  OrganisationRole,
  QuickEditStatus,
} from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/$appId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const APPS = "/app/organisations/12/apps";
const PATH = `${APPS}/3`;
const PARAMS = { organisationId: "12", appId: "3" };
const ABOUT = { organisation_ref_id: "12", ref_id: "3" };
const APP = {
  ref_id: "3",
  name: "Groceries",
  description: "What to buy",
  archived: false,
  status: AppStatus.READY,
  template: "python-cli",
  template_version: "0.2.0",
};

const config = vi.hoisted(() => ({
  GLOBAL_PROPERTIES: { agentBackend: "pretend" },
}));
vi.mock("@octopon/core/config-server", () => config);

describe("opening an app", () => {
  it.each([
    ["python-cli", "Command line program"],
    // It is not one of ours any more.
    ["gone", "gone"],
  ])("loads it, with what people call %s", async (template, title) => {
    const app = { ...APP, template };
    apiClient.useCase.loadApp.mockResolvedValue({ app } as never);
    apiClient.useCase.findAppTemplates.mockResolvedValue({
      templates: SOME_TEMPLATES,
    });
    apiClient.useCase.findQuickEdits.mockResolvedValue({
      quick_edits: [aQuickEdit()],
    });

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual({
      organisationId: "12",
      app,
      hasAgent: true,
      openQuickEdit: aQuickEdit(),
      templateTitle: title,
    });
    expect(apiClient.useCase.loadApp).toHaveBeenCalledWith(ABOUT);
  });

  it.each([
    ["pretend", true],
    ["noop", false],
  ])("has no open quick edit with the agent %s", async (agent, hasAgent) => {
    config.GLOBAL_PROPERTIES.agentBackend = agent;
    apiClient.useCase.loadApp.mockResolvedValue({ app: APP } as never);
    apiClient.useCase.findAppTemplates.mockResolvedValue({ templates: [] });
    if (hasAgent) {
      apiClient.useCase.findQuickEdits.mockResolvedValue({
        quick_edits: [aQuickEdit({ status: QuickEditStatus.ACCEPTED })],
      });
    }

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toMatchObject({
      hasAgent,
      openQuickEdit: null,
    });
  });

  it("finds nothing at the address of no app", async () => {
    apiClient.useCase.loadApp.mockRejectedValue(makeApiError(404));
    apiClient.useCase.findAppTemplates.mockResolvedValue({ templates: [] });

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it("is called by its name", () => {
    expect(page.handle.label({ loaderData: { app: APP } } as never)).toBe(
      "Groceries",
    );
    expect(page.handle.label({} as never)).toBe("App");
  });
});

describe("changing an app", () => {
  it.each([
    [
      { row: "name", name: "Shop" },
      {
        name: { should_change: true, value: "Shop" },
        description: { should_change: false },
      },
    ],
    [
      { row: "description", description: "All of it" },
      {
        name: { should_change: false },
        description: { should_change: true, value: "All of it" },
      },
    ],
    [
      { row: "description", description: " " },
      {
        name: { should_change: false },
        description: { should_change: true, value: null },
      },
    ],
  ])("saves only the row %j", async (row, change) => {
    apiClient.useCase.updateApp.mockResolvedValue(undefined as never);

    const result = await page.action(
      actionArgs(PATH, { intent: "row", ...row }, PARAMS),
    );

    expect(apiClient.useCase.updateApp).toHaveBeenCalledWith({
      ...ABOUT,
      ...change,
    });
    expect(result).toMatchObject({ theType: "no-error-no-data" });
  });

  it("tries again, and stays there", async () => {
    apiClient.useCase.finishApp.mockResolvedValue(undefined as never);

    const result = await page.action(
      actionArgs(PATH, { intent: "finish" }, PARAMS),
    );

    expect(apiClient.useCase.finishApp).toHaveBeenCalledWith(ABOUT);
    expect(result).toMatchObject({ theType: "no-error-no-data" });
  });

  it.each([
    ["archive", "archiveApp", APPS],
    ["restore", "restoreApp", PATH],
    ["remove", "removeApp", `${APPS}?apps[show]=archived`],
  ] as const)("does %s, and goes on", async (intent, useCase, to) => {
    apiClient.useCase[useCase].mockResolvedValue(undefined as never);

    const result = await page.action(
      actionArgs(`${PATH}?apps[show]=archived`, { intent }, PARAMS),
    );

    expect(apiClient.useCase[useCase]).toHaveBeenCalledWith(ABOUT);
    expect(locationOf(result)).toBe(to);
  });

  it("says what the server refused", async () => {
    apiClient.useCase.archiveApp.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "It cannot be archived")),
    );

    expect(
      await page.action(actionArgs(PATH, { intent: "archive" }, PARAMS)),
    ).toMatchObject({
      theType: "some-error-no-data",
      globalError: "It cannot be archived",
    });
  });
});

describe("an app, shown", () => {
  function show(
    archived: boolean,
    role: OrganisationRole,
    status = AppStatus.READY,
    others: object = {},
  ) {
    const posts = recordPosts();
    const rendered = renderRoute(page, {
      path: PATH,
      loaderData: {
        organisationId: "12",
        app: { ...APP, archived, status },
        hasAgent: true,
        openQuickEdit: null,
        templateTitle: "Command line program",
        ...others,
      },
      action: posts.action,
      wrapper: signedInPage({
        organisation: { ref_id: "12", name: "Looms", role },
      }),
    });
    return { ...rendered, posts };
  }

  it("saves the name when it is left", async () => {
    const { user, posts } = show(false, OrganisationRole.MEMBER);

    await user.type(await screen.findByRole("textbox", { name: "Name" }), "!");
    await user.tab();

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "row", row: "name", name: "Groceries!" });
  });

  it("says what it was made from", async () => {
    show(false, OrganisationRole.MEMBER);

    expect(await screen.findByLabelText("Made from")).toHaveValue(
      "Command line program, version 0.2.0",
    );
    expect(screen.queryByText(/not ready/u)).toBeNull();
    expect(screen.queryByRole("button", { name: "Try again" })).toBeNull();
    expect(screen.getByRole("link", { name: "Files" })).toHaveAttribute(
      "href",
      `${PATH}/files`,
    );
    expect(screen.getByRole("link", { name: "History" })).toHaveAttribute(
      "href",
      `${PATH}/history`,
    );
  });

  it("leads to its quick edits, and says how far an open one is", async () => {
    show(false, OrganisationRole.MEMBER, AppStatus.READY, {
      openQuickEdit: aQuickEdit(),
    });

    expect(
      await screen.findByRole("link", { name: "Quick edits Working" }),
    ).toHaveAttribute("href", `${PATH}/quick-edits`);
  });

  it("says so if there is no agent", async () => {
    show(false, OrganisationRole.MEMBER, AppStatus.READY, { hasAgent: false });

    expect(await screen.findByText(/There is no agent here/u)).toBeVisible();
    expect(screen.queryByRole("link", { name: /Quick edits/u })).toBeNull();
  });

  it.each([false, true])(
    "tries again if it is not ready, archived: %s",
    async (archived) => {
      const { user, posts } = show(
        archived,
        OrganisationRole.MEMBER,
        AppStatus.CREATING,
      );

      expect(await screen.findByText(/This app is not ready/u)).toBeVisible();
      expect(screen.queryByRole("link", { name: "Files" })).toBeNull();
      await user.click(screen.getByRole("button", { name: "Try again" }));

      await expect.poll(() => posts.last()).toMatchObject({ intent: "finish" });
    },
  );

  it("archives without asking, as that can be undone", async () => {
    const { user, posts } = show(false, OrganisationRole.MEMBER);

    await user.click(await screen.findByRole("button", { name: "Menu" }));
    await user.click(screen.getByRole("menuitem", { name: /Archive/u }));

    await expect.poll(() => posts.last()).toEqual({ intent: "archive" });
  });

  it("only restores one that is archived, for a member", async () => {
    const { user, posts } = show(true, OrganisationRole.MEMBER);

    expect(await screen.findByText(/This app is archived/u)).toBeVisible();
    expect(screen.getByRole("textbox", { name: "Name" })).toBeDisabled();
    expect(screen.queryByText(/Delete permanently/u)).toBeNull();
    expect(screen.queryByRole("button", { name: "Menu" })).toBeNull();
    await user.click(screen.getByRole("button", { name: "Restore" }));

    await expect.poll(() => posts.last()).toMatchObject({ intent: "restore" });
  });

  it("deletes one that is archived for an owner, who types its name", async () => {
    const { user, posts } = show(true, OrganisationRole.OWNER);

    await user.click(await screen.findByRole("button", { name: "Menu" }));
    await user.click(
      screen.getByRole("menuitem", { name: /Delete permanently/u }),
    );
    await user.type(
      await screen.findByLabelText("Type “Groceries” to go on"),
      "Groceries",
    );
    await user.click(screen.getByRole("button", { name: "Delete" }));

    await expect.poll(() => posts.last()).toEqual({ intent: "remove" });
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the app.",
  });
});
