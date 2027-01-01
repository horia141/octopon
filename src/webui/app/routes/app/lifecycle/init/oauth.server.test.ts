// @vitest-environment node
import {
  AUTH_TOKEN_NAME,
  GOOGLE_OAUTH_STATE_COOKIE_NAME,
  SIGN_IN_PROBLEM_NAME,
} from "@octopon/core/infra/names";
import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { actionArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { saveOauthState } from "@octopon/core/users/oauth/oauth-state.server";
import { afterEach, describe, expect, it, vi } from "vitest";

import {
  connectNatively,
  connectWithCode,
  goOn,
  signInNatively,
  signInWithCode,
  urlsOnTheWay,
  urlsToConnect,
} from "~/routes/app/lifecycle/init/oauth.server";
import { getSession } from "~/sessions";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
const { globalProperties } = vi.hoisted(() => ({
  globalProperties: {
    env: "production",
    hostedGlobalWebUiUrl: "https://app.example.com",
  },
}));
vi.mock("@octopon/core/config-server", () => ({
  GLOBAL_PROPERTIES: globalProperties,
}));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    webUiUrl: "https://mine.example.com",
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

const INVITE = "6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c";
const LOGIN = "/app/lifecycle/login/local/login";

afterEach(() => {
  globalProperties.env = "production";
});

describe("the way to Google and back", () => {
  function urls(query: string) {
    return urlsOnTheWay(
      new Request(`https://mine.example.com/prepare?${query}`),
      "google",
    );
  }

  it("goes by the hosted web UI, and ends here with what they left with", () => {
    expect(urls(`timezone=Europe/Bucharest&invite=${INVITE}`)).toEqual({
      ready_url: "https://app.example.com/app/lifecycle/init/google/ready",
      callback_success_url: `https://mine.example.com/app/lifecycle/init/google/create-or-login-user?timezone=Europe%2FBucharest&invite=${INVITE}`,
      callback_failure_url: `https://mine.example.com${LOGIN}?invite=${INVITE}`,
    });
  });

  it("goes by the hosted one for Apple, also from a local one", () => {
    globalProperties.env = "local";

    expect(
      urlsOnTheWay(new Request("https://mine.example.com/prepare"), "apple"),
    ).toMatchObject({
      ready_url: "https://app.example.com/app/lifecycle/init/apple/ready",
      callback_success_url:
        "https://mine.example.com/app/lifecycle/init/apple/create-or-login-user",
    });
  });

  it("goes by itself for a local one", () => {
    globalProperties.env = "local";

    expect(urls("invite=nonsense")).toEqual({
      ready_url: "https://mine.example.com/app/lifecycle/init/google/ready",
      callback_success_url:
        "https://mine.example.com/app/lifecycle/init/google/create-or-login-user",
      callback_failure_url: `https://mine.example.com${LOGIN}`,
    });
  });
});

it("goes the same way to connect it, and ends at the account", () => {
  expect(urlsToConnect("apple")).toEqual({
    ready_url: "https://app.example.com/app/lifecycle/init/apple/ready",
    callback_success_url:
      "https://mine.example.com/app/lifecycle/link/apple/link-auth",
    callback_failure_url: "https://mine.example.com/app/account",
  });
});

describe("going on from the page that everybody comes back to", () => {
  const URLS = {
    callback_success_url: "https://mine.example.com/success?invite=1",
    callback_failure_url: `https://mine.example.com${LOGIN}`,
  };

  function goTo(
    answer: { code?: string; error?: string; user?: string },
    urls = URLS,
  ) {
    return goOn({ state: "s.sig", ...answer }, () => Promise.resolve(urls));
  }

  it("takes the code along", async () => {
    expect(locationOf(await goTo({ code: "c" }))).toBe(
      "https://mine.example.com/success?invite=1&state=s.sig&code=c",
    );
  });

  it("takes along what they are called, if it was said", async () => {
    const response = await goTo({ code: "c", user: '{"name":{}}' });

    expect(new URL(locationOf(response)!).searchParams.get("user")).toBe(
      '{"name":{}}',
    );
  });

  it.each([{ code: "c" }, { error: "user_cancelled_authorize" }])(
    "never posts on what was posted: %j",
    async (answer) => {
      expect((await goTo(answer)).status).toBe(303);
    },
  );

  it.each([{ error: "access_denied" }, {}])(
    "is back at signing in for %j",
    async (answer) => {
      expect(locationOf(await goTo(answer))).toBe(URLS.callback_failure_url);
    },
  );

  it.each(["callback_success_url", "callback_failure_url"])(
    "never goes to another site, as the %s",
    async (name) => {
      await expect(
        goTo({ code: "c" }, { ...URLS, [name]: "https://example.org/steal" }),
      ).rejects.toMatchObject({ status: 401 });
    },
  );

  it("does not follow a state that is not ours", async () => {
    const refuse = (status: number) =>
      goOn({ state: "forged", code: "c" }, () =>
        Promise.reject(makeApiError(status)),
      );

    await expect(refuse(422)).rejects.toMatchObject({ status: 401 });
    // Anything else is a failure of the server.
    await expect(refuse(500)).rejects.toMatchObject({ status: 500 });
  });
});

describe("signing in with what they came back with", () => {
  const signIn = vi.fn();

  async function comeBack(query = "state=s&code=c", left: string | null = "s") {
    const headers = new Headers();
    if (left !== null) {
      const cookie = await saveOauthState("google", left, true);
      headers.set("Cookie", cookie.split(";")[0]);
    }
    return signInWithCode(
      new Request(`https://mine.example.com/come-back?${query}`, { headers }),
      "google",
      signIn,
    );
  }

  function itIs(user: { verified: boolean }, is_new: boolean) {
    signIn.mockResolvedValue({ user, is_new, auth_token_ext: "t" });
  }

  async function sessionOf(response: Response) {
    const cookies = response.headers.getSetCookie();
    // They cannot come back with the same state again.
    expect(cookies[1]).toMatch(
      new RegExp(`^${GOOGLE_OAUTH_STATE_COOKIE_NAME}=.*Max-Age=0`),
    );
    return await getSession(cookies[0]);
  }

  it.each([
    ["did not leave from here", "s", null],
    ["left with another state", "s", "another"],
  ])("refuses who %s", async (_who, state, left) => {
    await expect(comeBack(`state=${state}&code=c`, left)).rejects.toMatchObject(
      { status: 401 },
    );
    expect(signIn).not.toHaveBeenCalled();
  });

  it("goes to the app", async () => {
    itIs({ verified: true }, false);

    const response = await comeBack();

    expect(locationOf(response)).toBe("/app");
    expect((await sessionOf(response)).get(AUTH_TOKEN_NAME)).toBe("t");
    expect(signIn).toHaveBeenCalledWith(apiClient, {
      code: "c",
      ready_url: "https://app.example.com/app/lifecycle/init/google/ready",
      user_timezone: "UTC",
    });
  });

  it("uses the invite that somebody new came with", async () => {
    itIs({ verified: true }, true);
    apiClient.useCase.acceptInvite.mockResolvedValue({
      organisation_ref_id: "7",
    });

    expect(locationOf(await comeBack(`state=s&code=c&invite=${INVITE}`))).toBe(
      "/app/organisations/7/apps",
    );
    expect(apiClient.useCase.acceptInvite).toHaveBeenCalledWith({
      external_id: INVITE,
    });
  });

  it.each([
    ["was here before", true, false],
    ["has to verify their address", false, true],
  ])(
    "leaves the invite to its page for who %s",
    async (_who, verified, isNew) => {
      itIs({ verified }, isNew);

      expect(
        locationOf(await comeBack(`state=s&code=c&invite=${INVITE}`)),
      ).toBe(`/app/lifecycle/invite/${INVITE}`);
      expect(apiClient.useCase.acceptInvite).not.toHaveBeenCalled();
    },
  );

  it("leaves an invite that is for another address to its page", async () => {
    itIs({ verified: true }, true);
    apiClient.useCase.acceptInvite.mockRejectedValue(makeApiError(422));

    expect(locationOf(await comeBack(`state=s&code=c&invite=${INVITE}`))).toBe(
      `/app/lifecycle/invite/${INVITE}`,
    );
  });

  it.each([
    [
      validationErrorBody(null, "Sign in with your password instead."),
      "Sign in with your password instead.",
    ],
    [
      validationErrorBody("user_timezone", "There is none"),
      "That did not work. Please try again.",
    ],
  ])("is back at signing in, which says why not: %j", async (body, problem) => {
    signIn.mockRejectedValue(makeApiError(422, body));

    const response = await comeBack(`state=s&code=c&invite=${INVITE}`);

    expect(locationOf(response)).toBe(`${LOGIN}?invite=${INVITE}`);
    const session = await sessionOf(response);
    expect(session.get(SIGN_IN_PROBLEM_NAME)).toBe(problem);
    expect(session.get(AUTH_TOKEN_NAME)).toBeUndefined();
  });

  it("fails if the server does", async () => {
    signIn.mockRejectedValue(makeApiError(500));

    await expect(comeBack()).rejects.toMatchObject({ status: 500 });
  });
});

describe("connecting what they came back with", () => {
  const connect = vi.fn();

  async function comeBack(left = "s") {
    const cookie = await saveOauthState("google", left, true);
    return connectWithCode(
      new Request("https://mine.example.com/come-back?state=s&code=c", {
        headers: { Cookie: cookie.split(";")[0] },
      }),
      "google",
      connect,
    );
  }

  it("is back at the account", async () => {
    connect.mockResolvedValue(undefined);

    const response = await comeBack();

    expect(locationOf(response)).toBe("/app/account");
    expect(connect).toHaveBeenCalledWith(apiClient, {
      code: "c",
      ready_url: "https://app.example.com/app/lifecycle/init/google/ready",
    });
    // Only the state is forgotten. Who is signed in stays as it is.
    expect(response.headers.getSetCookie()).toEqual([
      expect.stringMatching(
        new RegExp(`^${GOOGLE_OAUTH_STATE_COOKIE_NAME}=.*Max-Age=0`),
      ),
    ]);
  });

  it("refuses who left with another state", async () => {
    await expect(comeBack("another")).rejects.toMatchObject({ status: 401 });
    expect(connect).not.toHaveBeenCalled();
  });

  it("is back at the account, which says why not", async () => {
    connect.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "Somebody else has it")),
    );

    const response = await comeBack();

    expect(locationOf(response)).toBe("/app/account");
    const session = await getSession(response.headers.getSetCookie()[1]);
    expect(session.get(SIGN_IN_PROBLEM_NAME)).toBe("Somebody else has it");
  });

  it("fails if the server does", async () => {
    connect.mockRejectedValue(makeApiError(500));

    await expect(comeBack()).rejects.toMatchObject({ status: 500 });
  });
});

describe("signing in with what the phone gave", () => {
  const signIn = vi.fn();

  function post(form: Record<string, string>) {
    const path = `/native?timezone=Europe/Bucharest&invite=${INVITE}`;
    return signInNatively(actionArgs(path, form).request, signIn);
  }

  it.each([
    [{ code: "c" }, null],
    [{ code: "c", user: "{}" }, "{}"],
  ])("takes the timezone and invite along: %j", async (form, userJson) => {
    signIn.mockResolvedValue({
      user: { verified: true },
      is_new: true,
      auth_token_ext: "t",
    });
    apiClient.useCase.acceptInvite.mockResolvedValue({
      organisation_ref_id: "7",
    });

    const response = await post(form);

    expect(signIn).toHaveBeenCalledWith(
      apiClient,
      { code: "c", user_timezone: "Europe/Bucharest" },
      userJson,
    );
    expect(locationOf(response)).toBe("/app/organisations/7/apps");
    const session = await getSession(response.headers.get("Set-Cookie"));
    expect(session.get(AUTH_TOKEN_NAME)).toBe("t");
  });

  it("is back at signing in, which says why not", async () => {
    signIn.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "Try again")),
    );

    const response = await post({ code: "c" });

    expect(locationOf(response)).toBe(`${LOGIN}?invite=${INVITE}`);
    const session = await getSession(response.headers.get("Set-Cookie"));
    expect(session.get(SIGN_IN_PROBLEM_NAME)).toBe("Try again");
  });
});

describe("connecting what the phone gave", () => {
  const connect = vi.fn();

  function post() {
    return connectNatively(
      actionArgs("/native", { code: "c" }).request,
      connect,
    );
  }

  it("is back at the account", async () => {
    connect.mockResolvedValue(undefined);

    const response = await post();

    expect(connect).toHaveBeenCalledWith(apiClient, { code: "c" });
    expect(locationOf(response)).toBe("/app/account");
    expect(response.headers.get("Set-Cookie")).toBeNull();
  });

  it("is back at the account, which says why not", async () => {
    connect.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "Somebody else has it")),
    );

    const response = await post();

    expect(locationOf(response)).toBe("/app/account");
    const session = await getSession(response.headers.get("Set-Cookie"));
    expect(session.get(SIGN_IN_PROBLEM_NAME)).toBe("Somebody else has it");
  });
});
