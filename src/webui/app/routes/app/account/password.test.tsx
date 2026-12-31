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
import { saveRecoveryToken } from "@octopon/core/users/recovery-token.server";
import { UserAuthMethod } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/account/password";

// Under the DOM the tests run in, a response hides its Set-Cookie: the
// cookies are checked where they are made.
vi.mock("@octopon/core/users/recovery-token.server", async (importOriginal) => {
  const actual =
    await importOriginal<
      typeof import("@octopon/core/users/recovery-token.server")
    >();
  return { ...actual, saveRecoveryToken: vi.fn(actual.saveRecoveryToken) };
});
vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { sessionCookieSecure: true },
}));

const PATH = "/app/account/password";
const NEW = { newPassword: "new-one", newPasswordRepeat: "new-one" };
const CHANGE = {
  intent: "change-password",
  currentPassword: "old-one",
  ...NEW,
};

describe("the password", () => {
  it.each([
    [[UserAuthMethod.LOCAL, UserAuthMethod.GOOGLE], true],
    [[UserAuthMethod.GOOGLE], false],
  ])("is there or not for %j", async (auth_methods, hasPassword) => {
    apiClient.useCase.loadUser.mockResolvedValue({ auth_methods } as never);

    expect(await page.loader(loaderArgs(PATH))).toEqual({ hasPassword });
  });

  it("fails as the server does", async () => {
    apiClient.useCase.loadUser.mockRejectedValue(makeApiError(500));

    await expect(page.loader(loaderArgs(PATH))).rejects.toMatchObject({
      status: 500,
    });
  });

  it("is changed, and they are back at their account", async () => {
    apiClient.useCase.changePassword.mockResolvedValue(undefined as never);

    const result = await page.action(actionArgs(PATH, CHANGE));

    expect(apiClient.useCase.changePassword).toHaveBeenCalledWith({
      current_password: "old-one",
      new_password: "new-one",
      new_password_repeat: "new-one",
    });
    expect(locationOf(result)).toBe("/app/account");
  });

  it("is added, and they see its recovery token", async () => {
    apiClient.useCase.addLocalAuth.mockResolvedValue({
      new_recovery_token: "rt-new",
    });

    const result = (await page.action(
      actionArgs(PATH, { intent: "add-password", ...NEW }),
    )) as Response;

    expect(apiClient.useCase.addLocalAuth).toHaveBeenCalledWith({
      new_password: "new-one",
      new_password_repeat: "new-one",
    });
    expect(locationOf(result)).toBe(
      "/app/lifecycle/util/local/show-recovery-token",
    );
    // Its cookie does not come along with a move inside the app.
    expect(result.headers.get("X-Remix-Reload-Document")).toBe("true");
    expect(saveRecoveryToken).toHaveBeenCalledWith("rt-new", true);
  });

  it("says what the server refused", async () => {
    apiClient.useCase.changePassword.mockRejectedValue(
      makeApiError(422, validationErrorBody("current_password", "Wrong")),
    );

    expect(await page.action(actionArgs(PATH, CHANGE))).toMatchObject({
      fieldErrors: { "/current_password": "Wrong" },
    });
  });
});

describe("the password, shown", () => {
  function show(hasPassword: boolean) {
    const posts = recordPosts();
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { hasPassword },
      action: posts.action,
      wrapper: signedInPage(),
    });
    return { user, posts };
  }

  it("takes the current one to change it", async () => {
    const { user, posts } = show(true);

    await user.type(
      await screen.findByLabelText("Current password"),
      "old-one",
    );
    await user.type(screen.getByLabelText("New password"), "new-one");
    await user.type(screen.getByLabelText("Repeat new password"), "new-one");
    await user.click(screen.getByRole("button", { name: "Change" }));

    await expect.poll(() => posts.last()).toEqual(CHANGE);
  });

  it("asks who has none for a new one only", async () => {
    const { user, posts } = show(false);

    await user.type(await screen.findByLabelText("New password"), "new-one");
    await user.type(screen.getByLabelText("Repeat new password"), "new-one");
    expect(screen.queryByLabelText("Current password")).toBeNull();
    await user.click(screen.getByRole("button", { name: "Add" }));

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "add-password", ...NEW });
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening your password.",
  });
});
