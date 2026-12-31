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
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/lifecycle/email-verification/verify";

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

const PATH = "/app/lifecycle/email-verification/verify";
const LOGIN = "/app/lifecycle/login/local/login";

describe("verifying the address", () => {
  it("knows which address the code went to", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { verified: false, email_address: "ada@example.com" },
    } as never);

    expect(await page.loader(loaderArgs(PATH))).toEqual({
      emailAddress: "ada@example.com",
    });
  });

  it.each([
    ["whoever verified it on", { verified: true }, "/app"],
    ["whoever is not signed in to do so", null, LOGIN],
  ])("sends %s", async (_who, user, to) => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({ user } as never);

    const thrown = await page.loader(loaderArgs(PATH)).catch((it) => it);

    expect(locationOf(thrown)).toBe(to);
  });

  it("goes to the app with the right code", async () => {
    apiClient.useCase.verifyEmailVerificationAttempt.mockResolvedValue({
      verified: true,
      needs_new_code: false,
    });

    const result = await page.action(
      actionArgs(PATH, { intent: "verify", code: " 123456 " }),
    );

    expect(
      apiClient.useCase.verifyEmailVerificationAttempt,
    ).toHaveBeenCalledWith({ code: "123456" });
    expect(locationOf(result)).toBe("/app");
  });

  it.each([
    ["is in the organisation", true, "/app/organisations/12/apps"],
    [
      "sees on its page what is wrong",
      false,
      "/app/lifecycle/invite/6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c",
    ],
  ])("whoever was invited %s", async (_what, works, to) => {
    apiClient.useCase.verifyEmailVerificationAttempt.mockResolvedValue({
      verified: true,
      needs_new_code: false,
    });
    if (works) {
      apiClient.useCase.acceptInvite.mockResolvedValue({
        organisation_ref_id: "12",
      });
    } else {
      apiClient.useCase.acceptInvite.mockRejectedValue(makeApiError(422));
    }

    const result = await page.action(
      actionArgs(`${PATH}?invite=6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c`, {
        intent: "verify",
        code: "1",
      }),
    );

    expect(locationOf(result)).toBe(to);
    expect(apiClient.useCase.acceptInvite).toHaveBeenCalledWith({
      external_id: "6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c",
    });
  });

  it("says that a code is wrong, and when it takes no more tries", async () => {
    const wrong = actionArgs(PATH, { intent: "verify", code: "1" });
    const again = actionArgs(PATH, { intent: "verify", code: "1" });
    apiClient.useCase.verifyEmailVerificationAttempt
      .mockResolvedValueOnce({ verified: false, needs_new_code: false })
      .mockResolvedValueOnce({ verified: false, needs_new_code: true });

    expect(await page.action(wrong)).toEqual({
      theType: "some-error-no-data",
      globalError: "The code is wrong.",
      fieldErrors: {},
    });
    expect(await page.action(again)).toMatchObject({
      globalError: expect.stringContaining("Please ask for a new one"),
      needsNewCode: true,
    });
  });

  it("sends a new code", async () => {
    apiClient.useCase.createEmailVerificationAttempt.mockResolvedValue(null);

    expect(await page.action(actionArgs(PATH, { intent: "resend" }))).toEqual({
      theType: "no-error-some-data",
      data: { codeResent: true },
    });
  });

  it.each([
    [429, { globalError: "No", resendRateLimited: true }],
    [502, { globalError: "No" }],
    [422, { globalError: "No" }],
  ])("shows what the server said with a %s", async (status, shown) => {
    apiClient.useCase.createEmailVerificationAttempt.mockRejectedValue(
      makeApiError(status, validationErrorBody(null, "No")),
    );

    expect(
      await page.action(actionArgs(PATH, { intent: "resend" })),
    ).toMatchObject({ theType: "some-error-no-data", ...shown });
  });

  it("signs out whoever asks, or whose session expired meanwhile", async () => {
    expect(
      locationOf(await page.action(actionArgs(PATH, { intent: "sign-out" }))),
    ).toBe(LOGIN);

    apiClient.useCase.createEmailVerificationAttempt.mockRejectedValue(
      makeApiError(401, {}),
    );
    expect(
      locationOf(await page.action(actionArgs(PATH, { intent: "resend" }))),
    ).toBe(LOGIN);
  });
});

describe("verifying the address, shown", () => {
  function show(answer: object = { theType: "no-error-no-data" }) {
    const posts = recordPosts(answer);
    const rendered = renderRoute(page, {
      path: PATH,
      loaderData: { emailAddress: "ada@example.com" },
      action: posts.action,
    });
    return { posts, ...rendered };
  }

  it("asks for the code that went to the address, and posts it", async () => {
    const { posts, user } = show();

    expect(await screen.findByText("ada@example.com")).toBeInTheDocument();
    await user.type(screen.getByLabelText("Code"), "123456");
    await user.click(screen.getByRole("button", { name: "Verify" }));

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "verify", code: "123456" });
  });

  it("says that a new code is on its way", async () => {
    const { user } = show({
      theType: "no-error-some-data",
      data: { codeResent: true },
    });

    await user.click(
      await screen.findByRole("button", { name: "Send a new code" }),
    );

    expect(await screen.findByRole("status")).toHaveTextContent(
      "A new code is on its way.",
    );
  });

  it("takes no code that cannot work, and offers a new one", async () => {
    const { user } = show({
      theType: "some-error-no-data",
      globalError: "Ask for a new one.",
      fieldErrors: {},
      needsNewCode: true,
    });

    await user.click(await screen.findByRole("button", { name: "Verify" }));
    await screen.findByText("Ask for a new one.");

    await expect
      .poll(() => screen.getByRole("button", { name: "Send a new code" }))
      .toBeEnabled();
    expect(screen.getByLabelText("Code")).toBeDisabled();
    expect(screen.getByRole("button", { name: "Verify" })).toBeDisabled();
  });

  it("offers no new code while too many were asked for", async () => {
    const { user } = show({
      theType: "some-error-no-data",
      globalError: "Too many.",
      fieldErrors: {},
      resendRateLimited: true,
    });

    await user.click(
      await screen.findByRole("button", { name: "Send a new code" }),
    );
    await screen.findByText("Too many.");

    await expect.poll(() => screen.getByLabelText("Code")).toBeEnabled();
    expect(
      screen.getByRole("button", { name: "Send a new code" }),
    ).toBeDisabled();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error:
      "Something went wrong with verifying your email address. Please try again.",
  });
});
