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
import { OrganisationRole, UserRole } from "@octopon/webapi-client";
import { screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/about/members/$memberId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const MEMBERS = "/app/organisations/12/about/members";
const PATH = `${MEMBERS}/31`;
const PARAMS = { organisationId: "12", memberId: "31" };
const ABOUT = { organisation_ref_id: "12", ref_id: "31" };
const { OWNER, MEMBER } = OrganisationRole;
const BOB = {
  ref_id: "31",
  user_ref_id: "2",
  name: "Bob",
  email_address: "bob@example.com",
  role: MEMBER,
  joined_time: "2026-12-31T21:00:00Z",
};

describe("a member", () => {
  function post(intent: string) {
    return page.action(actionArgs(PATH, { intent }, PARAMS));
  }

  it("is loaded from their organisation", async () => {
    const loaded = { member: BOB, is_only_owner: false };
    apiClient.useCase.loadMember.mockResolvedValue(loaded);

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual({
      organisationId: "12",
      ...loaded,
    });
    expect(apiClient.useCase.loadMember).toHaveBeenCalledWith(ABOUT);
  });

  it("is not there once they left", async () => {
    apiClient.useCase.loadMember.mockRejectedValue(makeApiError(404));

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it.each([
    ["make-owner", OWNER],
    ["make-member", MEMBER],
  ])("gets another role with %s", async (intent, role) => {
    apiClient.useCase.changeMemberRole.mockResolvedValue(null);

    expect(locationOf(await post(intent))).toBe(PATH);
    expect(apiClient.useCase.changeMemberRole).toHaveBeenCalledWith({
      ...ABOUT,
      role,
    });
  });

  it("is removed", async () => {
    apiClient.useCase.removeMember.mockResolvedValue(null);

    expect(locationOf(await post("remove"))).toBe(MEMBERS);
    expect(apiClient.useCase.removeMember).toHaveBeenCalledWith(ABOUT);
  });

  it("leaves, and starts where they do without the organisation", async () => {
    apiClient.useCase.leaveOrganisation.mockResolvedValue(null);

    expect(locationOf(await post("leave"))).toBe("/app");
    expect(apiClient.useCase.leaveOrganisation).toHaveBeenCalledWith({
      organisation_ref_id: "12",
    });
  });

  it("stays when the server refuses, which says why", async () => {
    apiClient.useCase.leaveOrganisation.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "It needs an owner")),
    );

    expect(await post("leave")).toMatchObject({
      globalError: "It needs an owner",
    });
  });
});

describe("a member, shown", () => {
  /** Bob, as seen by somebody with this role, who can be Bob. */
  function show(
    by: { userId: string; role: OrganisationRole },
    bob: { role?: OrganisationRole; isOnlyOwner?: boolean } = {},
  ) {
    const posts = recordPosts();
    const rendered = renderRoute(page, {
      path: PATH,
      loaderData: {
        organisationId: "12",
        member: { ...BOB, role: bob.role ?? MEMBER },
        is_only_owner: bob.isOnlyOwner ?? false,
      },
      action: posts.action,
      wrapper: signedInPage({
        user: {
          ref_id: by.userId,
          name: "",
          email_address: "",
          timezone: "UTC",
          role: UserRole.STANDARD,
        },
        organisation: { ref_id: "12", name: "Looms", role: by.role },
      }),
    });
    return { posts, ...rendered };
  }

  async function actions() {
    await screen.findByLabelText("Joined");
    return screen
      .getAllByRole("button")
      .map((it) => it.textContent)
      .filter((it) => /member|owner|Remove|Leave/u.test(it));
  }

  it("is called by their name in the path, once that is known", () => {
    const label = (loaderData: unknown) =>
      page.handle.label({ loaderData, pathname: PATH, params: {} });

    expect(label({ member: BOB })).toBe("Bob");
    expect(label(undefined)).toBe("Member");
  });

  it("says who they are", async () => {
    show({ userId: "1", role: MEMBER });

    expect(await screen.findByLabelText("Name")).toHaveValue("Bob");
    expect(screen.getByLabelText("Email address")).toHaveValue(
      "bob@example.com",
    );
    expect(screen.getByLabelText("Role")).toHaveValue("Member");
    expect(screen.getByLabelText("Joined")).toHaveValue("Dec 31, 2026");
  });

  it.each([
    ["another member", { userId: "1", role: MEMBER }, {}, []],
    ["an owner", { userId: "1", role: OWNER }, {}, ["Make an owner", "Remove"]],
    [
      "an owner, of another one",
      { userId: "1", role: OWNER },
      { role: OWNER },
      ["Make a member", "Remove"],
    ],
    ["themselves", { userId: "2", role: MEMBER }, {}, ["Leave"]],
    [
      "themselves, as an owner",
      { userId: "2", role: OWNER },
      { role: OWNER },
      ["Become a member", "Leave"],
    ],
    [
      "themselves, as the only owner",
      { userId: "2", role: OWNER },
      { role: OWNER, isOnlyOwner: true },
      [],
    ],
  ])("shows %s only what they may do", async (_who, by, bob, expected) => {
    show(by, bob);

    expect(await actions()).toEqual(expected);
  });

  it("says why the only owner has to stay", async () => {
    show({ userId: "2", role: OWNER }, { role: OWNER, isOnlyOwner: true });

    expect(
      await screen.findByText(/You are the only owner/u),
    ).toBeInTheDocument();
  });

  it("changes a role that can be changed back without asking", async () => {
    const { posts, user } = show({ userId: "1", role: OWNER });

    await user.click(
      await screen.findByRole("button", { name: "Make an owner" }),
    );

    await expect.poll(() => posts.last()).toEqual({ intent: "make-owner" });
  });

  it.each([
    ["Remove", "Remove Bob?", "remove", "1"],
    ["Leave", "Leave Looms?", "leave", "2"],
    ["Become a member", "Become a member?", "make-member", "2"],
  ])("asks before %s", async (action, question, intent, userId) => {
    const { posts, user } = show({ userId, role: OWNER }, { role: OWNER });

    await user.click(await screen.findByRole("button", { name: action }));
    expect(posts.last()).toBeUndefined();
    const dialog = screen.getByRole("dialog", { name: question });
    await user.click(within(dialog).getByRole("button", { name: action }));

    await expect.poll(() => posts.last()).toEqual({ intent });
  });

  it("says when there is none", async () => {
    renderRoute(page, {
      path: PATH,
      loader: () => {
        throw new Response("", { status: 404 });
      },
    });

    expect(
      await screen.findByText(/There is no such member/u),
    ).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the member.",
  });
});
