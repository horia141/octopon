import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import {
  itExplainsLoadErrors,
  locationOf,
} from "@octopon/core/testing/route-page";
import { saveRecoveryToken } from "@octopon/core/users/recovery-token.server";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/lifecycle/util/local/show-recovery-token";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/lifecycle/util/local/show-recovery-token";

describe("the page that shows a recovery token", () => {
  it("shows the token that it was handed", async () => {
    const args = loaderArgs(PATH);
    const cookie = await saveRecoveryToken("rt-123", true);
    args.request.headers.set("Cookie", cookie.split(";")[0]);

    expect(await page.loader(args)).toEqual({
      recoveryToken: "rt-123",
      next: "/app",
    });
  });

  it("goes on with an invite that is still to be used", async () => {
    const args = loaderArgs(
      `${PATH}?invite=6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c`,
    );
    const cookie = await saveRecoveryToken("rt-123", true);
    args.request.headers.set("Cookie", cookie.split(";")[0]);

    expect(await page.loader(args)).toMatchObject({
      next: "/app/lifecycle/invite/6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c",
    });
  });

  it("takes none from the address, and goes to the app without one", async () => {
    const args = loaderArgs(`${PATH}?recoveryToken=rt-123`);

    expect(locationOf(await page.loader(args))).toBe("/app");
  });
});

describe("the page that shows a recovery token, shown", () => {
  it("shows the token, and copies it", async () => {
    const { user } = renderRoute(page, {
      path: PATH,
      loaderData: { recoveryToken: "rt-123", next: "/app" },
    });

    expect(await screen.findByText("rt-123")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Copy" }));

    // The user events stand in a clipboard of their own.
    expect(await navigator.clipboard.readText()).toBe("rt-123");
    expect(
      await screen.findByRole("button", { name: "Copied" }),
    ).toBeDisabled();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error:
      "Something went wrong with showing your recovery token. Please try again.",
  });
});
