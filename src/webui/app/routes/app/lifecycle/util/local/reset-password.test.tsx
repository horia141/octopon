import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { actionArgs } from "@octopon/core/testing/route-args";
import { locationOf, recordPosts } from "@octopon/core/testing/route-page";
import { WithGoogleApple } from "@octopon/core/testing/with-google-apple";
import { saveRecoveryToken } from "@octopon/core/users/recovery-token.server";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/lifecycle/util/local/reset-password";
import { commitSession } from "~/sessions";

// Under the DOM the tests run in, a response hides its Set-Cookie: the
// cookies are checked where they are made.
vi.mock("~/sessions", async (importOriginal) => {
  const actual = await importOriginal<typeof import("~/sessions")>();
  return { ...actual, commitSession: vi.fn(actual.commitSession) };
});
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
  SERVICE_PROPERTIES: {
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

const PATH = "/app/lifecycle/util/local/reset-password";
const FORM = {
  emailAddress: "ada@example.com",
  recoveryToken: "rt-old",
  newPassword: "new-one",
  newPasswordRepeat: "new-one",
};

describe("resetting a password with the recovery token", () => {
  it("resets it, signs in and shows the new token", async () => {
    apiClient.useCase.resetPassword.mockResolvedValue({
      new_recovery_token: "rt-new",
    });
    apiClient.useCase.loginLocal.mockResolvedValue({ auth_token_ext: "t" });

    const result = (await page.action(actionArgs(PATH, FORM))) as Response;

    expect(apiClient.useCase.resetPassword).toHaveBeenCalledWith({
      email_address: "ada@example.com",
      recovery_token: "rt-old",
      new_password: "new-one",
      new_password_repeat: "new-one",
    });
    expect(apiClient.useCase.loginLocal).toHaveBeenCalledWith({
      email_address: "ada@example.com",
      password: "new-one",
    });
    expect(locationOf(result)).toBe(
      "/app/lifecycle/util/local/show-recovery-token",
    );
    // The cookie of the token goes only to the page itself, not to the data of
    // it that a move inside the app asks for.
    expect(result.headers.get("X-Remix-Reload-Document")).toBe("true");
    const session = vi.mocked(commitSession).mock.lastCall?.[0];
    expect(session?.get(AUTH_TOKEN_NAME)).toBe("t");
    expect(saveRecoveryToken).toHaveBeenCalledWith("rt-new", true);
  });

  it("says what the server refused", async () => {
    apiClient.useCase.resetPassword.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "Wrong")),
    );

    expect(await page.action(actionArgs(PATH, FORM))).toMatchObject({
      theType: "some-error-no-data",
      globalError: expect.stringContaining("Wrong"),
    });
    expect(commitSession).not.toHaveBeenCalled();
  });
});

describe("resetting a password, shown", () => {
  it("posts what is filled in", async () => {
    const posts = recordPosts();
    const { user } = renderRoute(page, { path: PATH, action: posts.action });

    await screen.findByLabelText("Email address");
    for (const [label, value] of [
      ["Email address", "ada@example.com"],
      ["Recovery token", "rt-old"],
      ["New password", "new-one"],
      ["Repeat new password", "new-one"],
    ]) {
      await user.type(screen.getByLabelText(label), value);
    }
    await user.click(screen.getByRole("button", { name: "Reset password" }));

    await expect
      .poll(() => posts.last())
      .toEqual({
        intent: "reset-password",
        emailAddress: "ada@example.com",
        recoveryToken: "rt-old",
        newPassword: "new-one",
        newPasswordRepeat: "new-one",
      });
  });

  it("says who has none to reset, where there is Google", async () => {
    renderRoute(page, { path: PATH, wrapper: WithGoogleApple });

    expect(
      await screen.findByText(/If you signed up with Google or Apple/),
    ).toBeInTheDocument();
  });

  it("says what is wrong with what was filled in", async () => {
    const { user } = renderRoute(page, {
      path: PATH,
      action: recordPosts({
        theType: "some-error-no-data",
        globalError: "Something is off.",
        fieldErrors: {},
      }).action,
    });

    await user.click(
      await screen.findByRole("button", { name: "Reset password" }),
    );

    expect(await screen.findByText("Something is off.")).toBeInTheDocument();
  });
});
