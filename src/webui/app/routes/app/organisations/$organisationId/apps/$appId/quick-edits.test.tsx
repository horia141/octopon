import { aQuickEdit } from "@octopon/core/builder/sub/quick_edit/testing/quick-edit";
import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { QuickEditStatus } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/$appId/quick-edits";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const APP_PATH = "/app/organisations/12/apps/3";
const PATH = `${APP_PATH}/quick-edits`;
const PARAMS = { organisationId: "12", appId: "3" };
const APP = { ref_id: "3", name: "Groceries", archived: false };

describe("opening the quick edits of an app", () => {
  it("loads them", async () => {
    apiClient.useCase.loadApp.mockResolvedValue({ app: APP } as never);
    apiClient.useCase.findQuickEdits.mockResolvedValue({
      quick_edits: [aQuickEdit()],
    });

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual({
      organisationId: "12",
      app: APP,
      quickEdits: [aQuickEdit()],
    });
    expect(apiClient.useCase.findQuickEdits).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      app_ref_id: "3",
    });
  });

  it("finds nothing at the address of no app", async () => {
    apiClient.useCase.loadApp.mockRejectedValue(makeApiError(404));
    apiClient.useCase.findQuickEdits.mockRejectedValue(makeApiError(404));

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });
});

describe("the quick edits of an app", () => {
  function show(quickEdits: unknown[], archived = false) {
    renderRoute(page, {
      path: PATH,
      loaderData: {
        organisationId: "12",
        app: { ...APP, archived },
        quickEdits,
      },
      wrapper: signedInPage(),
    });
  }

  it("say what was asked, by whom, when, and how far it is", async () => {
    show([
      aQuickEdit(),
      aQuickEdit({ ref_id: "4", status: QuickEditStatus.ACCEPTED }),
    ]);

    const [open, over] = await screen.findAllByRole("link", {
      name: /^Count twice/u,
    });
    expect(open).toHaveTextContent("Ada, Jan 30, 2027, 9:30 PM");
    expect(open).toHaveTextContent("Working");
    expect(open).toHaveAttribute("href", `${PATH}/5`);
    expect(over).toHaveTextContent("Accepted");
    // There can be only one.
    expect(screen.queryByRole("link", { name: "New" })).toBeNull();
  });

  it("can be added to if none is open", async () => {
    show([aQuickEdit({ status: QuickEditStatus.DISCARDED })]);
    expect(await screen.findByRole("link", { name: "New" })).toHaveAttribute(
      "href",
      `${PATH}/new`,
    );
  });

  it("start with the first one, unless the app is archived", async () => {
    show([]);
    expect(await screen.findByText(/with New/u)).toBeVisible();

    show([], true);
    expect(
      await screen.findByText("Nothing was changed here with an agent."),
    ).toBeVisible();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the quick edits.",
  });
});
