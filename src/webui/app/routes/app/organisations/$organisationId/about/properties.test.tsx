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
import { OrganisationRole } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/about/properties";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/organisations/12/about/properties";
const PARAMS = { organisationId: "12" };
const ORGANISATION = {
  ref_id: "12",
  name: "Analytical Engines",
  created_time: "2026-01-02T10:00:00Z",
};
const RENAME = { intent: "row", row: "name", name: "Looms" };

describe("the properties of an organisation", () => {
  it("are loaded, with what whoever asks may do", async () => {
    const loaded = { organisation: ORGANISATION, role: OrganisationRole.OWNER };
    apiClient.useCase.loadOrganisation.mockResolvedValue(loaded as never);

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual(loaded);
    expect(apiClient.useCase.loadOrganisation).toHaveBeenCalledWith({
      organisation_ref_id: "12",
    });
  });

  it("are not there for who is not in it", async () => {
    apiClient.useCase.loadOrganisation.mockRejectedValue(makeApiError(404));

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it("have a name that is changed", async () => {
    apiClient.useCase.updateOrganisation.mockResolvedValue(undefined as never);

    const result = await page.action(actionArgs(PATH, RENAME, PARAMS));

    expect(apiClient.useCase.updateOrganisation).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      name: { should_change: true, value: "Looms" },
    });
    expect(result).toMatchObject({ theType: "no-error-no-data" });
  });

  it("say what the server refused", async () => {
    apiClient.useCase.updateOrganisation.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "It is too long")),
    );

    expect(await page.action(actionArgs(PATH, RENAME, PARAMS))).toMatchObject({
      theType: "some-error-no-data",
      globalError: "It is too long",
    });
  });
});

describe("the properties of an organisation, shown", () => {
  function show(role: OrganisationRole) {
    const posts = recordPosts();
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { organisation: ORGANISATION, role },
      action: posts.action,
      wrapper: signedInPage(),
    });
    return { posts, user };
  }

  it("save the name when an owner leaves it", async () => {
    const { posts, user } = show(OrganisationRole.OWNER);

    const name = await screen.findByRole("textbox", { name: "Name" });
    expect(screen.getByRole("textbox", { name: "Created" })).toHaveValue(
      "Jan 2, 2026",
    );
    await user.clear(name);
    await user.type(name, "Looms");
    await user.tab();

    await expect.poll(() => posts.last()).toEqual(RENAME);
  });

  it("are only for reading for a member", async () => {
    show(OrganisationRole.MEMBER);

    const name = await screen.findByRole("textbox", { name: "Name" });
    expect(name).toHaveValue("Analytical Engines");
    expect(name).toHaveAttribute("readonly");
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the properties.",
  });
});
