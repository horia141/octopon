import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { UserAuthMethod, UserRole } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/admin";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/admin";
const ADA = {
  ref_id: "1",
  name: "Ada",
  email_address: "ada@example.com",
  role: UserRole.ADMIN,
  verified: true,
  auth_sign_up_method: UserAuthMethod.LOCAL,
  organisation_count: 2,
};
const BOB = {
  ...ADA,
  ref_id: "2",
  name: "Bob",
  email_address: "bob@example.com",
  role: UserRole.STANDARD,
  verified: false,
};

describe("the list of users", () => {
  it("has the ones that the server says", async () => {
    const found = { users: [ADA, BOB] };
    apiClient.useCase.adminFindUsers.mockResolvedValue(found);

    expect(await page.loader(loaderArgs(PATH))).toBe(found);
  });

  it("is not there for somebody who is not an admin", async () => {
    apiClient.useCase.adminFindUsers.mockRejectedValue(makeApiError(406));

    await expect(page.loader(loaderArgs(PATH))).rejects.toMatchObject({
      status: 404,
    });
  });

  it("opens each, and says what is special about them", async () => {
    renderRoute(page, {
      path: PATH,
      loaderData: { users: [ADA, BOB] },
      wrapper: signedInPage(),
    });

    expect(
      await screen.findByRole("link", {
        name: "Ada (ada@example.com) You Admin",
      }),
    ).toHaveAttribute("href", "/app/admin/1");
    expect(
      screen.getByRole("link", { name: "Bob (bob@example.com) Not verified" }),
    ).toHaveAttribute("href", "/app/admin/2");
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with finding the users.",
  });
});
