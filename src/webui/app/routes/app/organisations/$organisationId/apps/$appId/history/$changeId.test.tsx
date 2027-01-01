import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { SourceContent, SourceFileChange } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/$appId/history/$changeId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const ID = "a".repeat(40);
const HISTORY = "/app/organisations/12/apps/3/history";
const PATH = `${HISTORY}/${ID}`;
const PARAMS = { organisationId: "12", appId: "3", changeId: ID };
const DIFF = {
  change: {
    id: ID,
    author: "Ada",
    made_at: "2027-01-30T21:30:00Z",
    title: "Count twice",
    text: "Once was not enough.",
  },
  files: [
    {
      path: "src/main.py",
      change: SourceFileChange.CHANGED,
      content: SourceContent.TEXT,
      lines: "@@ -1 +1 @@\n-print(1)\n+print(2)",
    },
  ],
};

describe("opening a change", () => {
  it("loads it", async () => {
    apiClient.useCase.loadAppChange.mockResolvedValue({ diff: DIFF });

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual({
      organisationId: "12",
      appId: "3",
      diff: DIFF,
    });
    expect(apiClient.useCase.loadAppChange).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      app_ref_id: "3",
      change_id: ID,
    });
  });

  it.each([ID, "nothing"])(
    "finds nothing at the address of no change: %s",
    async (changeId) => {
      apiClient.useCase.loadAppChange.mockRejectedValue(makeApiError(404));

      await expect(
        page.loader(loaderArgs(PATH, { ...PARAMS, changeId })),
      ).rejects.toMatchObject({ status: 404 });
    },
  );

  it("is called by what it says", () => {
    expect(page.handle.label({ loaderData: { diff: DIFF } } as never)).toBe(
      "Count twice",
    );
    expect(page.handle.label({} as never)).toBe("Change");
  });
});

describe("a change, shown", () => {
  function show(diff: unknown) {
    renderRoute(page, {
      path: PATH,
      loaderData: { organisationId: "12", appId: "3", diff },
      wrapper: signedInPage(),
    });
  }

  it("says why, who, when, and what it did to each file", async () => {
    show(DIFF);

    expect(
      await screen.findByRole("heading", { name: "Count twice" }),
    ).toBeVisible();
    expect(screen.getByText("Once was not enough.")).toBeVisible();
    expect(screen.getByText("Ada, Jan 30, 2027, 9:30 PM")).toBeVisible();
    expect(
      screen.getByRole("region", { name: "What changed in src/main.py" }),
    ).toHaveTextContent("-print(1) +print(2)");
    expect(screen.queryByText(/changed nothing/u)).toBeNull();
    expect(screen.getByRole("link", { name: "Close" })).toHaveAttribute(
      "href",
      HISTORY,
    );
  });

  it("says so if it did nothing to them", async () => {
    show({ change: { ...DIFF.change, text: "" }, files: [] });

    expect(await screen.findByText(/It changed nothing/u)).toBeVisible();
    expect(screen.queryByText("Once was not enough.")).toBeNull();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the change.",
  });
});
