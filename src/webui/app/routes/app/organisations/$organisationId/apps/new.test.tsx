import { SOME_TEMPLATES } from "@octopon/core/apps/sub/template/testing/template";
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
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/new";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/organisations/12/apps/new";

describe("the templates to create an app from", () => {
  it("are all that there are", async () => {
    apiClient.useCase.findAppTemplates.mockResolvedValue({
      templates: SOME_TEMPLATES,
    });

    expect(
      await page.loader(loaderArgs(PATH, { organisationId: "12" })),
    ).toEqual({ templates: SOME_TEMPLATES });
  });

  it("fail with what the server says", async () => {
    apiClient.useCase.findAppTemplates.mockRejectedValue(makeApiError(500));

    await expect(
      page.loader(loaderArgs(PATH, { organisationId: "12" })),
    ).rejects.toMatchObject({ status: 500 });
  });
});

describe("creating an app", () => {
  it.each([
    ["What to buy", "What to buy"],
    ["  ", null],
  ])("opens it, described as %j", async (typed, description) => {
    apiClient.useCase.createApp.mockResolvedValue({
      new_app: { ref_id: "3" },
    } as never);

    const result = await page.action(
      actionArgs(
        PATH,
        { name: "Groceries", description: typed, template: "empty" },
        { organisationId: "12" },
      ),
    );

    expect(apiClient.useCase.createApp).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      name: "Groceries",
      description,
      template: "empty",
    });
    expect(locationOf(result)).toBe("/app/organisations/12/apps/3");
  });

  it("says what the server refused", async () => {
    apiClient.useCase.createApp.mockRejectedValue(
      makeApiError(422, validationErrorBody("name", "It has no name")),
    );

    expect(
      await page.action(
        actionArgs(
          PATH,
          { name: "", description: "", template: "empty" },
          { organisationId: "12" },
        ),
      ),
    ).toMatchObject({
      theType: "some-error-no-data",
      fieldErrors: { "/name": "It has no name" },
    });
  });

  it("needs something to start from", async () => {
    expect(
      await page.action(
        actionArgs(
          PATH,
          { name: "Groceries", description: "" },
          { organisationId: "12" },
        ),
      ),
    ).toMatchObject({
      fieldErrors: { "/template": "Pick what the app starts from" },
    });
    expect(apiClient.useCase.createApp).not.toHaveBeenCalled();
  });
});

describe("creating an app, shown", () => {
  it("posts what is filled in", async () => {
    const posts = recordPosts();
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { templates: SOME_TEMPLATES },
      action: posts.action,
      wrapper: signedInPage(),
    });

    await user.type(await screen.findByLabelText("Name"), "Groceries");
    await user.type(
      screen.getByLabelText("Description (optional)"),
      "What to buy",
    );
    await user.click(screen.getByRole("radio", { name: "Empty" }));
    await user.click(screen.getByRole("button", { name: "Create" }));

    await expect
      .poll(() => posts.last())
      .toMatchObject({
        name: "Groceries",
        description: "What to buy",
        template: "empty",
      });
  });

  it("says so while it is made, and is not pressed again", async () => {
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { templates: SOME_TEMPLATES },
      // Which takes longer than this test.
      action: () => new Promise(() => undefined),
      wrapper: signedInPage(),
    });

    await user.click(await screen.findByRole("button", { name: "Create" }));

    expect(
      await screen.findByRole("button", { name: "Creating…" }),
    ).toBeDisabled();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with creating the app.",
  });
});
