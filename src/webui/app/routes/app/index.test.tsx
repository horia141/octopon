import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  locationOf,
} from "@octopon/core/testing/route-page";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/index";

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

const PATH = "/app";

describe("the app", () => {
  it("knows who is signed in", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { name: "Ada", email_address: "ada@example.com", verified: true },
    } as never);

    expect(await page.loader(loaderArgs(PATH))).toEqual({
      name: "Ada",
      emailAddress: "ada@example.com",
    });
  });

  it("sends whoever no longer is to sign in again", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({ user: null });

    const thrown = await page.loader(loaderArgs(PATH)).catch((it) => it);

    expect(locationOf(thrown)).toBe("/app/lifecycle/login/local/login");
  });

  it("sends whoever has to verify their address to do that first", async () => {
    apiClient.useCase.loadTopLevelInfo.mockResolvedValue({
      user: { verified: false },
    } as never);

    const thrown = await page.loader(loaderArgs(PATH)).catch((it) => it);

    expect(locationOf(thrown)).toBe("/app/lifecycle/email-verification/verify");
  });
});

describe("the app, shown", () => {
  it("says who is signed in, and signs them out", async () => {
    const signedOut = vi.fn();
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { name: "Ada", emailAddress: "ada@example.com" },
      routes: [
        {
          path: "/app/lifecycle/logout",
          action: () => {
            signedOut();
            return null;
          },
        },
      ],
    });

    expect(await screen.findByText("Ada")).toBeInTheDocument();
    expect(screen.getByText("ada@example.com")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Sign out" }));

    await expect.poll(() => signedOut).toHaveBeenCalled();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with this page.",
  });
});
