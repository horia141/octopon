import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { actionArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  locationOf,
  recordPosts,
} from "@octopon/core/testing/route-page";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/new";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/organisations/new";

describe("creating an organisation", () => {
  it("opens it", async () => {
    apiClient.useCase.createOrganisation.mockResolvedValue({
      new_organisation: { ref_id: "12" },
    } as never);

    const result = await page.action(
      actionArgs(PATH, { name: "Analytical Engines" }),
    );

    expect(apiClient.useCase.createOrganisation).toHaveBeenCalledWith({
      name: "Analytical Engines",
    });
    expect(locationOf(result)).toBe("/app/organisations/12/apps");
  });

  it("says what the server refused", async () => {
    apiClient.useCase.createOrganisation.mockRejectedValue(
      makeApiError(422, validationErrorBody("name", "It has no name")),
    );

    expect(await page.action(actionArgs(PATH, { name: "" }))).toMatchObject({
      theType: "some-error-no-data",
      fieldErrors: { "/name": "It has no name" },
    });
  });
});

describe("creating an organisation, shown", () => {
  it("posts what is filled in", async () => {
    const posts = recordPosts();
    const { user } = renderRoute(page, { path: PATH, action: posts.action });

    await user.type(
      await screen.findByLabelText("Name"),
      "Analytical Engines{Enter}",
    );

    await expect
      .poll(() => posts.last())
      .toMatchObject({ name: "Analytical Engines" });
  });

  it("goes back to the list", async () => {
    renderRoute(page, { path: PATH });

    expect(await screen.findByRole("link", { name: "Close" })).toHaveAttribute(
      "href",
      "/app/organisations",
    );
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with creating the organisation.",
  });
});
