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
import type { AdminUserSummary } from "@octopon/webapi-client";
import { UserAuthMethod, UserRole } from "@octopon/webapi-client";
import { screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/admin/$userId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/admin/2";
const PARAMS = { userId: "2" };
const BOB = {
  ref_id: "2",
  name: "Bob",
  email_address: "bob@example.com",
  role: UserRole.STANDARD,
  verified: true,
  auth_sign_up_method: UserAuthMethod.LOCAL,
  organisation_count: 3,
};

describe("a user", () => {
  function post(intent: string) {
    return page.action(actionArgs(PATH, { intent }, PARAMS));
  }

  it("is loaded", async () => {
    const loaded = { user: BOB, auth_methods: [UserAuthMethod.LOCAL] };
    apiClient.useCase.adminLoadUser.mockResolvedValue(loaded);

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toBe(loaded);
    expect(apiClient.useCase.adminLoadUser).toHaveBeenCalledWith({
      ref_id: "2",
    });
  });

  it("is not there once their account is closed", async () => {
    apiClient.useCase.adminLoadUser.mockRejectedValue(makeApiError(410));

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it("becomes an admin", async () => {
    apiClient.useCase.promoteToAdmin.mockResolvedValue(null);

    expect(locationOf(await post("promote"))).toBe(PATH);
    expect(apiClient.useCase.promoteToAdmin).toHaveBeenCalledWith({
      ref_id: "2",
    });
  });

  it("is removed", async () => {
    apiClient.useCase.adminRemoveUser.mockResolvedValue(null);

    expect(locationOf(await post("remove"))).toBe("/app/admin");
    expect(apiClient.useCase.adminRemoveUser).toHaveBeenCalledWith({
      ref_id: "2",
    });
  });

  it("stays when the server refuses, which says why", async () => {
    apiClient.useCase.adminRemoveUser.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "An admin stays")),
    );

    expect(await post("remove")).toMatchObject({
      globalError: "An admin stays",
    });
  });
});

describe("a user, shown", () => {
  function show(bob: Partial<AdminUserSummary> = {}) {
    const posts = recordPosts();
    const rendered = renderRoute(page, {
      path: PATH,
      loaderData: {
        user: { ...BOB, ...bob },
        auth_methods: [UserAuthMethod.LOCAL, UserAuthMethod.GOOGLE],
      },
      action: posts.action,
      wrapper: signedInPage(),
    });
    return { posts, ...rendered };
  }

  it("is called by their name in the path, once that is known", () => {
    const label = (loaderData: unknown) =>
      page.handle.label({ loaderData, pathname: PATH, params: {} });

    expect(label({ user: BOB })).toBe("Bob");
    expect(label(undefined)).toBe("User");
  });

  it("says who they are, and only how many organisations they are in", async () => {
    show();

    expect(await screen.findByLabelText("Name")).toHaveValue("Bob");
    expect(screen.getByLabelText("Email address")).toHaveValue(
      "bob@example.com",
    );
    expect(screen.getByLabelText("Address verified")).toHaveValue("Yes");
    expect(screen.getByLabelText("Signed up with")).toHaveValue(
      "Email and password",
    );
    expect(screen.getByLabelText("Signs in with")).toHaveValue(
      "Email and password, Google",
    );
    expect(screen.getByLabelText("Role")).toHaveValue("Standard");
    expect(screen.getByLabelText("Organisations")).toHaveValue("3");
  });

  it("offers nothing about an admin", async () => {
    show({ role: UserRole.ADMIN, verified: false });

    expect(await screen.findByLabelText("Role")).toHaveValue("Admin");
    expect(screen.getByLabelText("Address verified")).toHaveValue("No");
    expect(screen.queryByRole("button", { name: "Make an admin" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Remove" })).toBeNull();
  });

  it.each([
    ["Make an admin", "Make Bob an admin?", "promote"],
    ["Remove", "Remove Bob?", "remove"],
  ])("asks before %s", async (action, question, intent) => {
    const { posts, user } = show();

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
      await screen.findByText(/There is no such user/u),
    ).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the user.",
  });
});
