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
import {
  InviteStatus,
  OrganisationRole,
  UserRole,
} from "@octopon/webapi-client";
import { screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/about/members/invites/$inviteId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { webUiUrl: "https://app.example.com" },
}));

const PATH = "/app/organisations/12/about/members/invites/7";
const PARAMS = { organisationId: "12", inviteId: "7" };
const ABOUT = { organisation_ref_id: "12", ref_id: "7" };
const LINK = "https://app.example.com/app/lifecycle/invite/i-7";
const INVITE = {
  ref_id: "7",
  external_id: "i-7",
  email_address: "bob@example.com",
  role: OrganisationRole.MEMBER,
  note: "Join us!",
  status: InviteStatus.PENDING,
  created_time: "2026-12-31T21:00:00Z",
  expires_time: "2027-01-30T21:00:00Z",
};

describe("an invite of an organisation", () => {
  it("has the link to send", async () => {
    apiClient.useCase.loadInvite.mockResolvedValue({ invite: INVITE });

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual({
      organisationId: "12",
      invite: INVITE,
      link: LINK,
    });
    expect(apiClient.useCase.loadInvite).toHaveBeenCalledWith(ABOUT);
  });

  it("is not there for who is no owner", async () => {
    apiClient.useCase.loadInvite.mockRejectedValue(makeApiError(406));

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it("can be revoked, and stays to see", async () => {
    apiClient.useCase.revokeInvite.mockResolvedValue(null);

    const result = await page.action(
      actionArgs(PATH, { intent: "revoke" }, PARAMS),
    );

    expect(apiClient.useCase.revokeInvite).toHaveBeenCalledWith(ABOUT);
    expect(locationOf(result)).toBe(PATH);
  });

  it("says why it cannot be", async () => {
    apiClient.useCase.revokeInvite.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "It was used")),
    );

    expect(
      await page.action(actionArgs(PATH, { intent: "revoke" }, PARAMS)),
    ).toMatchObject({ globalError: "It was used" });
  });
});

describe("an invite of an organisation, shown", () => {
  function show(changes: Partial<typeof INVITE> = {}) {
    const posts = recordPosts();
    const rendered = renderRoute(page, {
      path: PATH,
      loaderData: {
        organisationId: "12",
        invite: { ...INVITE, ...changes },
        link: LINK,
      },
      action: posts.action,
      wrapper: signedInPage({
        user: {
          ref_id: "1",
          name: "Ada",
          email_address: "ada@example.com",
          timezone: "Asia/Tokyo",
          role: UserRole.STANDARD,
        },
      }),
    });
    return { posts, ...rendered };
  }

  it("says all about it, in the timezone of who looks", async () => {
    show();

    expect(await screen.findByLabelText("Email address")).toHaveValue(
      "bob@example.com",
    );
    expect(screen.getByLabelText("Role")).toHaveValue("Member");
    expect(screen.getByLabelText("Status")).toHaveValue("Pending");
    expect(screen.getByLabelText("Created")).toHaveValue("Jan 1, 2027");
    expect(screen.getByLabelText("Expires")).toHaveValue("Jan 31, 2027");
    expect(screen.getByLabelText("Note")).toHaveValue("Join us!");
  });

  it("copies the link, or selects it to copy by hand", async () => {
    const { user } = show();

    const link = await screen.findByLabelText<HTMLInputElement>("Link");
    await user.click(link);
    expect(link.selectionEnd).toBe(LINK.length);
    await user.click(screen.getByRole("button", { name: "Copy link" }));

    // The user events stand in a clipboard of their own.
    expect(await navigator.clipboard.readText()).toBe(LINK);
    expect(
      await screen.findByRole("button", { name: "Copied" }),
    ).toBeInTheDocument();
  });

  it("asks before it is revoked", async () => {
    const { posts, user } = show();

    await user.click(await screen.findByRole("button", { name: "Revoke" }));
    expect(posts.last()).toBeUndefined();
    const dialog = screen.getByRole("dialog", {
      name: "Revoke the invite for bob@example.com?",
    });
    await user.click(within(dialog).getByRole("button", { name: "Revoke" }));

    await expect.poll(() => posts.last()).toEqual({ intent: "revoke" });
  });

  it("offers nothing to do once it cannot be used", async () => {
    show({ status: InviteStatus.EXPIRED, note: undefined });

    expect(await screen.findByLabelText("Status")).toHaveValue("Expired");
    expect(screen.queryByLabelText("Link")).toBeNull();
    expect(screen.queryByLabelText("Note")).toBeNull();
    expect(screen.queryByRole("button", { name: "Copy link" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Revoke" })).toBeNull();
  });

  it("says when there is none", async () => {
    renderRoute(page, {
      path: PATH,
      loader: () => {
        throw new Response("", { status: 404 });
      },
    });

    expect(
      await screen.findByText("There is no such invite."),
    ).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the invite.",
  });
});
