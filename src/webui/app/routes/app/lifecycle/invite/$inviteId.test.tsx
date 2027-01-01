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
import { WithGoogleApple } from "@octopon/core/testing/with-google-apple";
import { InviteStatus, OrganisationRole } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/lifecycle/invite/$inviteId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

const ID = "6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c";
const PATH = `/app/lifecycle/invite/${ID}`;
const PARAMS = { inviteId: ID };
const RECOVERY_TOKEN = "/app/lifecycle/util/local/show-recovery-token";
const INVITE = {
  status: InviteStatus.PENDING,
  email_address: "bob@example.com",
  organisation_name: "Analytical Engines",
  role: OrganisationRole.MEMBER,
  note: "Join us!",
  invited_by_name: "Ada",
  invited_by_email_address: "ada@example.com",
};
const SIGN_UP = {
  intent: "sign-up",
  userEmailAddress: "bob@example.com",
  userName: "Bob",
  userTimezone: "Europe/London",
  authPassword: "secret",
  authPasswordRepeat: "secret",
};

describe("opening an invite", () => {
  function opened(user: object | null, status = InviteStatus.PENDING) {
    apiClient.useCase.openInvite.mockResolvedValue({ ...INVITE, status });
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({ user } as never);
    return page.loader(loaderArgs(PATH, PARAMS));
  }

  it.each([
    ["nobody", null, null, false],
    [
      "whoever it is for",
      { email_address: "Bob@Example.com", verified: true },
      "Bob@Example.com",
      true,
    ],
    [
      "somebody else, whose address does not matter",
      { email_address: "carol@example.com", verified: false },
      "carol@example.com",
      false,
    ],
  ])(
    "knows that %s is signed in",
    async (_who, user, signedInAs, isForThem) => {
      expect(await opened(user)).toEqual({
        inviteId: ID,
        invite: INVITE,
        signedInAs,
        isForThem,
      });
    },
  );

  it("has them verify their address first, while it can be used", async () => {
    const user = { email_address: "bob@example.com", verified: false };

    const thrown = await opened(user).catch((it) => it);

    expect(locationOf(thrown)).toBe(
      `/app/lifecycle/email-verification/verify?invite=${ID}`,
    );
    expect(await opened(user, InviteStatus.REVOKED)).toMatchObject({
      isForThem: true,
    });
  });

  it("does not find what cannot be one", async () => {
    await expect(
      page.loader(loaderArgs("/app/lifecycle/invite/1", { inviteId: "1" })),
    ).rejects.toMatchObject({ status: 404 });
  });
});

describe("using an invite", () => {
  function signsUp(verified: boolean) {
    apiClient.useCase.initCreateUserLocal.mockResolvedValue({
      new_user: { ref_id: "2", verified },
      auth_token_ext: "t",
      recovery_token: "rt",
    } as never);
    return page.action(actionArgs(PATH, SIGN_UP, PARAMS));
  }

  it("joins right after signing up", async () => {
    apiClient.useCase.acceptInvite.mockResolvedValue({
      organisation_ref_id: "12",
    });

    expect(locationOf(await signsUp(true))).toBe(RECOVERY_TOKEN);
    expect(apiClient.useCase.acceptInvite).toHaveBeenCalledWith({
      external_id: ID,
    });
  });

  it("keeps the invite when that did not work", async () => {
    apiClient.useCase.acceptInvite.mockRejectedValue(makeApiError(422));

    expect(locationOf(await signsUp(true))).toBe(
      `${RECOVERY_TOKEN}?invite=${ID}`,
    );
  });

  it("keeps it for once the address is verified", async () => {
    expect(locationOf(await signsUp(false))).toBe(
      `${RECOVERY_TOKEN}?invite=${ID}`,
    );
    expect(apiClient.useCase.acceptInvite).not.toHaveBeenCalled();
  });

  it("joins with the account that somebody has", async () => {
    apiClient.useCase.acceptInvite.mockResolvedValue({
      organisation_ref_id: "12",
    });

    const result = await page.action(
      actionArgs(PATH, { intent: "accept" }, PARAMS),
    );

    expect(locationOf(result)).toBe("/app/organisations/12/apps");
  });

  it("signs out, and is back at the invite", async () => {
    const result = await page.action(
      actionArgs(PATH, { intent: "sign-out" }, PARAMS),
    );

    expect(locationOf(result)).toBe(PATH);
  });

  it("says what the server refused", async () => {
    apiClient.useCase.acceptInvite.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "It was revoked")),
    );

    expect(
      await page.action(actionArgs(PATH, { intent: "accept" }, PARAMS)),
    ).toMatchObject({ globalError: "It was revoked" });
  });
});

describe("an invite, shown", () => {
  function show(changes: object = {}, invite: object = {}) {
    const posts = recordPosts();
    const rendered = renderRoute(page, {
      path: PATH,
      loaderData: {
        inviteId: ID,
        invite: { ...INVITE, ...invite },
        signedInAs: null,
        isForThem: false,
        ...changes,
      },
      action: posts.action,
      wrapper: WithGoogleApple,
    });
    return { posts, ...rendered };
  }

  it("goes on with the invite after signing up with Google", async () => {
    show();

    expect(await screen.findByRole("link", { name: "Google" })).toHaveAttribute(
      "href",
      expect.stringContaining(`invite=${ID}`),
    );
  });

  it("has no Google for who is signed in", async () => {
    show({ signedInAs: "bob@example.com", isForThem: true });

    await screen.findByRole("button", { name: "Accept" });
    expect(screen.queryByRole("link", { name: "Google" })).toBeNull();
  });

  it("says who invites to what, and signs them up", async () => {
    const { posts, user } = show();

    expect(
      await screen.findByText(/Ada \(ada@example.com\)/u),
    ).toHaveTextContent(
      "Ada (ada@example.com) invited bob@example.com to be a member of Analytical Engines.",
    );
    expect(screen.getByText("Join us!")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Sign in" })).toHaveAttribute(
      "href",
      `/app/lifecycle/login/local/login?invite=${ID}`,
    );
    await user.type(screen.getByLabelText("Name"), "Bob");
    await user.click(screen.getByRole("button", { name: "Sign up" }));

    await expect
      .poll(() => posts.last())
      .toMatchObject({
        intent: "sign-up",
        userEmailAddress: "bob@example.com",
        userName: "Bob",
      });
  });

  it("lets whoever it is for accept", async () => {
    const { posts, user } = show(
      { signedInAs: "bob@example.com", isForThem: true },
      { role: OrganisationRole.OWNER, note: null },
    );

    expect(await screen.findByText(/to be an owner of/u)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Accept" }));

    await expect.poll(() => posts.last()).toEqual({ intent: "accept" });
    expect(screen.queryByLabelText("Name")).toBeNull();
  });

  it("offers somebody else to sign out", async () => {
    const { posts, user } = show({ signedInAs: "carol@example.com" });

    expect(
      await screen.findByText(/invite is for another address/u),
    ).toHaveTextContent("You are signed in as carol@example.com");
    expect(screen.queryByRole("button", { name: "Accept" })).toBeNull();
    await user.click(screen.getByRole("button", { name: "Sign out" }));

    await expect.poll(() => posts.last()).toEqual({ intent: "sign-out" });
  });

  it.each([
    [InviteStatus.USED, "was used already", null, "Sign in"],
    [InviteStatus.EXPIRED, "has expired", "bob@example.com", "Continue"],
    [InviteStatus.REVOKED, "was revoked", "carol@example.com", "Continue"],
  ])("says that it is %s", async (status, why, signedInAs, next) => {
    show(
      { signedInAs, isForThem: signedInAs === "bob@example.com" },
      { status },
    );

    expect(
      await screen.findByText(new RegExp(`This invite ${why}`, "u")),
    ).toHaveTextContent("ask Ada for a new one");
    expect(screen.getByRole("link", { name: next })).toHaveAttribute(
      "href",
      "/app",
    );
    expect(screen.queryByRole("button", { name: /Accept|Sign/u })).toBeNull();
  });

  it("says when there is none", async () => {
    renderRoute(page, {
      path: PATH,
      loader: () => {
        throw new Response("", { status: 404 });
      },
    });

    expect(
      await screen.findByText(/There is no such invite/u),
    ).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with the invite. Please try again.",
  });
});
