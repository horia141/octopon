import {
  AUTH_TOKEN_NAME,
  SIGN_IN_PROBLEM_NAME,
} from "@octopon/core/infra/names";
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
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/lifecycle/login/local/login";
import { commitSession, getSession } from "~/sessions";

// Under the DOM the tests run in, a response hides its Set-Cookie: the
// cookies are checked where they are made.
vi.mock("~/sessions", async (importOriginal) => {
  const actual = await importOriginal<typeof import("~/sessions")>();
  return { ...actual, commitSession: vi.fn(actual.commitSession) };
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

const PATH = "/app/lifecycle/login/local/login";
const INVITE = "6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c";
const INVITE_PAGE = `/app/lifecycle/invite/${INVITE}`;
const FORM = { emailAddress: "ada@example.com", password: "secret" };

describe("signing in", () => {
  it("sends whoever is signed in already on to the app", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { ref_id: "1" },
    } as never);

    expect(locationOf(await page.loader(loaderArgs(PATH)))).toBe("/app");
  });

  it("shows the form to anybody else", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({ user: null });

    expect(await page.loader(loaderArgs(PATH))).toMatchObject({
      data: { inviteId: null, signInProblem: null },
    });
    expect(commitSession).not.toHaveBeenCalled();
  });

  it("says once what went wrong at Google", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({ user: null });
    const session = await getSession();
    session.flash(SIGN_IN_PROBLEM_NAME, "Use your password");
    const args = loaderArgs(PATH);
    vi.spyOn(args.request.headers, "get").mockReturnValue(
      await commitSession(session),
    );

    expect(await page.loader(args)).toMatchObject({
      data: { signInProblem: "Use your password" },
    });
    const kept = vi.mocked(commitSession).mock.lastCall?.[0];
    expect(kept?.has(SIGN_IN_PROBLEM_NAME)).toBe(false);
  });

  it("signs them in and goes to the app", async () => {
    apiClient.useCase.loginLocal.mockResolvedValue({ auth_token_ext: "t" });

    const result = await page.action(actionArgs(PATH, FORM));

    expect(apiClient.useCase.loginLocal).toHaveBeenCalledWith({
      email_address: "ada@example.com",
      password: "secret",
    });
    expect(locationOf(result)).toBe("/app");
    const session = vi.mocked(commitSession).mock.lastCall?.[0];
    expect(session?.get(AUTH_TOKEN_NAME)).toBe("t");
  });

  it("goes back to the invite that they came from", async () => {
    apiClient.useCase.loginLocal.mockResolvedValue({ auth_token_ext: "t" });
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { ref_id: "1" },
    } as never);
    const path = `${PATH}?invite=${INVITE}`;

    expect(locationOf(await page.action(actionArgs(path, FORM)))).toBe(
      INVITE_PAGE,
    );
    expect(locationOf(await page.loader(loaderArgs(path)))).toBe(INVITE_PAGE);
  });

  it("says what the server refused", async () => {
    apiClient.useCase.loginLocal.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "Wrong")),
    );

    expect(await page.action(actionArgs(PATH, FORM))).toMatchObject({
      theType: "some-error-no-data",
      globalError: expect.stringContaining("Wrong"),
    });
    expect(commitSession).not.toHaveBeenCalled();
  });
});

describe("signing in, shown", () => {
  it.each([
    [null, "/app/lifecycle/init/local/create-user"],
    [INVITE, INVITE_PAGE],
  ])("with the invite %s signing up is at %s", async (inviteId, to) => {
    renderRoute(page, {
      path: PATH,
      loaderData: { inviteId, signInProblem: null },
    });

    expect(
      await screen.findByRole("link", { name: "Sign up" }),
    ).toHaveAttribute("href", to);
  });

  it("posts what is filled in", async () => {
    const posts = recordPosts();
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { inviteId: null, signInProblem: null },
      action: posts.action,
    });

    await screen.findByLabelText("Email address");
    for (const [label, value] of [
      ["Email address", "ada@example.com"],
      ["Password", "secret"],
    ]) {
      await user.type(screen.getByLabelText(label), value);
    }
    await user.click(screen.getByRole("button", { name: "Sign in" }));

    await expect
      .poll(() => posts.last())
      .toEqual({
        intent: "sign-in",
        emailAddress: "ada@example.com",
        password: "secret",
      });
  });

  it("has Google, and says what went wrong there", async () => {
    renderRoute(page, {
      path: PATH,
      loaderData: { inviteId: INVITE, signInProblem: "Use your password" },
      wrapper: WithGoogleApple,
    });

    expect(await screen.findByText("Use your password")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Google" })).toHaveAttribute(
      "href",
      expect.stringContaining(`invite=${INVITE}`),
    );
  });

  it("says what is wrong with what was filled in", async () => {
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { inviteId: null, signInProblem: null },
      action: recordPosts({
        theType: "some-error-no-data",
        globalError: "Something is off.",
        fieldErrors: {},
      }).action,
    });

    await user.click(await screen.findByRole("button", { name: "Sign in" }));

    expect(await screen.findByText("Something is off.")).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with signing in. Please try again.",
  });
});
