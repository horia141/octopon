import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { OrganisationRole } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/organisations";
const ENTRIES = [
  {
    organisation: { ref_id: "12", name: "Analytical Engines" },
    role: OrganisationRole.OWNER,
  },
  {
    organisation: { ref_id: "13", name: "Looms" },
    role: OrganisationRole.MEMBER,
  },
];

describe("the list of organisations", () => {
  it("has the ones that the server says", async () => {
    const found = { entries: ENTRIES } as never;
    apiClient.useCase.findOrganisations.mockResolvedValue(found);

    expect(await page.loader(loaderArgs(PATH))).toBe(found);
  });

  it("does not show when the server does not say", async () => {
    apiClient.useCase.findOrganisations.mockRejectedValue(new Error("a bug"));

    await expect(page.loader(loaderArgs(PATH))).rejects.toThrow("a bug");
  });

  it("opens each on its apps, and says what one may do there", async () => {
    renderRoute(page, { path: PATH, loaderData: { entries: ENTRIES } });

    expect(
      await screen.findByRole("link", { name: "Analytical Engines Owner" }),
    ).toHaveAttribute("href", "/app/organisations/12/apps");
    expect(
      screen.getByRole("link", { name: "Looms Member" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "New" })).toHaveAttribute(
      "href",
      "/app/organisations/new",
    );
  });

  it("says when there are none", async () => {
    renderRoute(page, { path: PATH, loaderData: { entries: [] } });

    expect(
      await screen.findByText("You are not in an organisation yet."),
    ).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with finding your organisations.",
  });
});
