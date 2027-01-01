import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/organisations/12/apps";
const GROCERIES = {
  ref_id: "3",
  name: "Groceries",
  description: "What to buy",
  archived: false,
  status: "ready",
};
const SHOP = {
  ref_id: "4",
  name: "Shop",
  description: null,
  archived: true,
  status: "ready",
};

describe("finding the apps of an organisation", () => {
  it("finds the archived ones too, for the filter", async () => {
    apiClient.useCase.findApps.mockResolvedValue({
      apps: [GROCERIES, SHOP],
    } as never);

    expect(
      await page.loader(loaderArgs(PATH, { organisationId: "12" })),
    ).toEqual({ organisationId: "12", apps: [GROCERIES, SHOP] });
    expect(apiClient.useCase.findApps).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      allow_archived: true,
    });
  });

  it("fails with what the server says", async () => {
    apiClient.useCase.findApps.mockRejectedValue(makeApiError(404));

    await expect(
      page.loader(loaderArgs(PATH, { organisationId: "12" })),
    ).rejects.toMatchObject({ status: 404 });
  });
});

describe("the apps of an organisation, shown", () => {
  function show(apps: object[]) {
    return renderRoute(page, {
      path: PATH,
      loaderData: { organisationId: "12", apps },
      wrapper: signedInPage(),
    });
  }

  it("lists the active ones, and the archived ones when asked", async () => {
    const { user } = show([GROCERIES, SHOP]);

    expect(
      await screen.findByRole("link", { name: /^Groceries.*What to buy$/u }),
    ).toHaveAttribute("href", `${PATH}/3`);
    expect(screen.queryByRole("link", { name: "Shop" })).toBeNull();

    await user.click(screen.getByRole("combobox", { name: "Show" }));
    await user.click(await screen.findByRole("option", { name: "Archived" }));

    // Opening one keeps the filter.
    expect(await screen.findByRole("link", { name: "Shop" })).toHaveAttribute(
      "href",
      `${PATH}/4?apps%5Bshow%5D=archived`,
    );
    expect(screen.queryByRole("link", { name: /Groceries/u })).toBeNull();
  });

  it("says which ones are not ready", async () => {
    show([GROCERIES, { ...SHOP, archived: false, status: "creating" }]);

    expect(
      await screen.findByRole("link", { name: "Shop Not ready" }),
    ).toBeVisible();
    expect(screen.getAllByText("Not ready")).toHaveLength(1);
  });

  it("has a way to create one, also when there are none", async () => {
    show([]);

    expect(
      await screen.findByText(/There are no apps here yet/u),
    ).toBeVisible();
    expect(screen.getByRole("link", { name: "New" })).toHaveAttribute(
      "href",
      `${PATH}/new`,
    );
  });

  it("says when only the filter leaves nothing", async () => {
    show([SHOP]);

    expect(
      await screen.findByText("All the apps here are archived."),
    ).toBeVisible();
  });

  it("says when none is archived", async () => {
    renderRoute(page, {
      path: `${PATH}?apps[show]=archived`,
      loaderData: { organisationId: "12", apps: [GROCERIES] },
      wrapper: signedInPage(),
    });

    expect(await screen.findByText("No app is archived.")).toBeVisible();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with finding the apps.",
  });
});
