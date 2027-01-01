import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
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
import { saveRecoveryToken } from "@octopon/core/users/recovery-token.server";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/lifecycle/init/local/create-user";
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
vi.mock("@octopon/core/common/timezone", () => ({
  guessTimezone: () => "Europe/Bucharest",
}));

const PATH = "/app/lifecycle/init/local/create-user";
const FORM = {
  userEmailAddress: "ada@example.com",
  userName: "Ada",
  userTimezone: "Europe/Bucharest",
  authPassword: "secret",
  authPasswordRepeat: "secret",
};

describe("signing up", () => {
  it("sends whoever is signed in already on to the app", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { ref_id: "1" },
    } as never);

    expect(locationOf(await page.loader(loaderArgs(PATH)))).toBe("/app");
  });

  it("shows the form to anybody else", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({ user: null });

    expect(await page.loader(loaderArgs(PATH))).toBeNull();
  });

  it("signs them up and in, and shows the recovery token", async () => {
    apiClient.useCase.initCreateUserLocal.mockResolvedValue({
      auth_token_ext: "t",
      recovery_token: "rt",
    } as never);

    const result = (await page.action(actionArgs(PATH, FORM))) as Response;

    expect(apiClient.useCase.initCreateUserLocal).toHaveBeenCalledWith({
      user_email_address: "ada@example.com",
      user_name: "Ada",
      user_timezone: "Europe/Bucharest",
      auth_password: "secret",
      auth_password_repeat: "secret",
    });
    expect(locationOf(result)).toBe(
      "/app/lifecycle/util/local/show-recovery-token",
    );
    // The cookie of the token goes only to the page itself, not to the data of
    // it that a move inside the app asks for.
    expect(result.headers.get("X-Remix-Reload-Document")).toBe("true");
    const session = vi.mocked(commitSession).mock.lastCall?.[0];
    expect(session?.get(AUTH_TOKEN_NAME)).toBe("t");
    expect(saveRecoveryToken).toHaveBeenCalledWith("rt", true);
  });

  it("says what the server refused", async () => {
    apiClient.useCase.initCreateUserLocal.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "Somebody has it")),
    );

    expect(await page.action(actionArgs(PATH, FORM))).toMatchObject({
      theType: "some-error-no-data",
      globalError: expect.stringContaining("Somebody has it"),
    });
    expect(commitSession).not.toHaveBeenCalled();
  });
});

describe("signing up, shown", () => {
  it("posts what is filled in", async () => {
    const posts = recordPosts();
    const { user } = renderRoute(page, { path: PATH, action: posts.action });

    await screen.findByLabelText("Email address");
    for (const [label, value] of [
      ["Email address", "ada@example.com"],
      ["Name", "Ada"],
      ["Password", "secret"],
      ["Repeat password", "secret"],
    ]) {
      await user.type(screen.getByLabelText(label), value);
    }
    await user.click(screen.getByRole("button", { name: "Sign up" }));

    await expect
      .poll(() => posts.last())
      .toEqual({
        intent: "sign-up",
        userEmailAddress: "ada@example.com",
        userName: "Ada",
        userTimezone: "Europe/Bucharest",
        authPassword: "secret",
        authPasswordRepeat: "secret",
      });
  });

  it("can be done with Google too, where there is that", async () => {
    renderRoute(page, { path: PATH, wrapper: WithGoogleApple });

    expect(
      await screen.findByRole("link", { name: "Google" }),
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

    await user.click(await screen.findByRole("button", { name: "Sign up" }));

    expect(await screen.findByText("Something is off.")).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with signing up. Please try again.",
  });
});
