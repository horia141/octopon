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
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { OrganisationRole } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/about/members/invite";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/organisations/12/about/members/invite";
const PARAMS = { organisationId: "12" };
const FORM = {
  emailAddress: "bob@example.com",
  role: OrganisationRole.OWNER,
  note: " Join us! ",
};

describe("inviting somebody", () => {
  it.each([
    [" Join us! ", "Join us!"],
    ["  ", null],
  ])("with the note '%s' opens the invite", async (note, sent) => {
    apiClient.useCase.createInvite.mockResolvedValue({
      new_invite: { ref_id: "7" },
    } as never);

    const result = await page.action(
      actionArgs(PATH, { ...FORM, note }, PARAMS),
    );

    expect(apiClient.useCase.createInvite).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      email_address: "bob@example.com",
      role: OrganisationRole.OWNER,
      note: sent,
    });
    expect(locationOf(result)).toBe(
      "/app/organisations/12/about/members/invites/7",
    );
  });

  it("says what the server refused", async () => {
    apiClient.useCase.createInvite.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "Bob is a member already")),
    );

    expect(await page.action(actionArgs(PATH, FORM, PARAMS))).toMatchObject({
      globalError: "Bob is a member already",
    });
  });
});

describe("inviting somebody, shown", () => {
  it("posts what is filled in, for a member unless told otherwise", async () => {
    const posts = recordPosts();
    const { user } = renderRoute(page, {
      path: PATH,
      action: posts.action,
      wrapper: signedInPage(),
    });

    await user.type(
      await screen.findByLabelText("Their email address"),
      "bob@example.com",
    );
    await user.click(screen.getByRole("button", { name: "Create" }));
    await expect
      .poll(() => posts.last())
      .toMatchObject({
        emailAddress: "bob@example.com",
        role: "member",
        note: "",
      });

    await expect
      .poll(() => screen.getByLabelText("Their email address"))
      .toBeEnabled();
    await user.click(screen.getByRole("combobox", { name: "Role" }));
    await user.click(await screen.findByRole("option", { name: "Owner" }));
    await user.click(screen.getByRole("button", { name: "Create" }));
    await expect.poll(() => posts.last()).toMatchObject({ role: "owner" });
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with creating the invite.",
  });

  it("says who can, to who cannot", async () => {
    renderRoute(page, {
      path: PATH,
      loader: () => {
        throw new Response("", { status: 404 });
      },
    });

    expect(
      await screen.findByText(/Only an owner of the organisation/u),
    ).toBeInTheDocument();
  });
});
