import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { InviteStatus, OrganisationRole } from "@octopon/webapi-client";
import { screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/about/members";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/organisations/12/about/members";
const MEMBERS = [
  {
    ref_id: "31",
    user_ref_id: "1",
    name: "Ada",
    email_address: "ada@example.com",
    role: OrganisationRole.OWNER,
  },
  {
    ref_id: "32",
    user_ref_id: "2",
    name: "Bob",
    email_address: "bob@example.com",
    role: OrganisationRole.MEMBER,
  },
];
const INVITES = [
  {
    ref_id: "7",
    email_address: "carol@example.com",
    role: OrganisationRole.OWNER,
    status: InviteStatus.PENDING,
  },
  {
    ref_id: "6",
    email_address: "bob@example.com",
    role: OrganisationRole.MEMBER,
    status: InviteStatus.USED,
  },
];

describe("finding who is in an organisation", () => {
  function find(role: OrganisationRole, organisationId = "12") {
    apiClient.useCase.loadOrganisation.mockResolvedValue({ role } as never);
    apiClient.useCase.findMembers.mockResolvedValue({
      members: MEMBERS,
    } as never);
    return page.loader(loaderArgs(PATH, { organisationId }));
  }

  it("finds the invites too, for an owner", async () => {
    apiClient.useCase.findInvites.mockResolvedValue({
      invites: INVITES,
    } as never);

    expect(await find(OrganisationRole.OWNER)).toEqual({
      organisationId: "12",
      members: MEMBERS,
      invites: INVITES,
    });
    expect(apiClient.useCase.findInvites).toHaveBeenCalledWith({
      organisation_ref_id: "12",
    });
  });

  it("does not ask for them for a member", async () => {
    expect(await find(OrganisationRole.MEMBER)).toMatchObject({
      invites: null,
    });
    expect(apiClient.useCase.findInvites).not.toHaveBeenCalled();
  });

  it("finds nobody where there is nothing", async () => {
    await expect(find(OrganisationRole.OWNER, "abc")).rejects.toMatchObject({
      status: 404,
    });
    apiClient.useCase.loadOrganisation.mockReset();
    apiClient.useCase.loadOrganisation.mockRejectedValue(makeApiError(404));
    await expect(
      page.loader(loaderArgs(PATH, { organisationId: "77" })),
    ).rejects.toMatchObject({ status: 404 });
  });
});

describe("the members, shown", () => {
  function show(invites: typeof INVITES | null) {
    return renderRoute(page, {
      path: PATH,
      loaderData: { organisationId: "12", members: MEMBERS, invites },
      wrapper: signedInPage(),
    });
  }

  it("say who somebody is, and what the others may do", async () => {
    show(null);

    expect(
      await screen.findByRole("link", {
        name: /^Ada \(ada@example.com\)\s*You\s*Owner$/u,
      }),
    ).toHaveAttribute("href", `${PATH}/31`);
    expect(
      screen.getByRole("link", { name: /^Bob \(bob@example.com\)\s*Member$/u }),
    ).toHaveAttribute("href", `${PATH}/32`);
  });

  it("show a member nothing of invites", async () => {
    show(null);

    await screen.findByRole("link", { name: /Bob/u });
    expect(screen.queryByText("Invites")).toBeNull();
    expect(screen.queryByRole("link", { name: "Invite" })).toBeNull();
  });

  it("have all the invites under them for an owner", async () => {
    show(INVITES);

    const invites = await screen.findByRole("region", { name: "Invites" });
    const links = within(invites).getAllByRole("link");
    expect(links.map((it) => it.getAttribute("href"))).toEqual([
      `${PATH}/invites/7`,
      `${PATH}/invites/6`,
    ]);
    expect(links[0]).toHaveTextContent("carol@example.comPendingOwner");
    expect(links[1]).toHaveTextContent("bob@example.comUsedMember");
    expect(screen.getByRole("link", { name: "Invite" })).toHaveAttribute(
      "href",
      `${PATH}/invite`,
    );
  });

  it("say when nobody was invited", async () => {
    show([]);

    expect(
      await screen.findByText("Nobody was invited yet."),
    ).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with finding the members.",
  });
});
