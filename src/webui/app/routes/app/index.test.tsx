import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  locationOf,
} from "@octopon/core/testing/route-page";
import { loadLastOrganisation } from "@octopon/core/users/sub/organisation/last-organisation.server";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/index";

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

const PATH = "/app";

describe("where somebody starts", () => {
  function areIn(...refIds: string[]) {
    apiClient.useCase.findOrganisations.mockResolvedValue({
      entries: refIds.map((ref_id) => ({ organisation: { ref_id } })),
    } as never);
  }

  it("is the organisation that they used last", async () => {
    areIn("12", "13");
    vi.mocked(loadLastOrganisation).mockResolvedValueOnce("13");

    expect(locationOf(await page.loader(loaderArgs(PATH)))).toBe(
      "/app/organisations/13/apps",
    );
  });

  it("is the first one, in another browser", async () => {
    areIn("12", "13");

    expect(locationOf(await page.loader(loaderArgs(PATH)))).toBe(
      "/app/organisations/12/apps",
    );
  });

  it("is a page of its own for who is in none", async () => {
    areIn();

    expect(await page.loader(loaderArgs(PATH))).toBeNull();
  });

  it("is not known when the server does not say", async () => {
    apiClient.useCase.findOrganisations.mockRejectedValue(new Error("a bug"));

    await expect(page.loader(loaderArgs(PATH))).rejects.toThrow("a bug");
  });
});

describe("the page for who is in no organisation", () => {
  it("has two ways to go on", async () => {
    renderRoute(page, { path: PATH });

    expect(
      await screen.findByRole("link", { name: "Create an organisation" }),
    ).toHaveAttribute("href", "/app/organisations/new");
    expect(screen.getByText(/Open the link/u)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Start" })).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with finding your organisations.",
  });
});
