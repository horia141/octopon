import { aQuickEdit } from "@octopon/core/builder/sub/quick_edit/testing/quick-edit";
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
import { QuickEditStatus } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/$appId/quick-edits/new";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const QUICK_EDITS = "/app/organisations/12/apps/3/quick-edits";
const PATH = `${QUICK_EDITS}/new`;
const PARAMS = { organisationId: "12", appId: "3" };

function findOne(status: QuickEditStatus) {
  apiClient.useCase.findQuickEdits.mockResolvedValue({
    quick_edits: [aQuickEdit({ status })],
  });
}

describe("asking for something new", () => {
  it("opens the one that is open already, if there is one", async () => {
    findOne(QuickEditStatus.DISCARDED);
    expect(await page.loader(loaderArgs(PATH, PARAMS))).toBeNull();

    findOne(QuickEditStatus.READY);
    expect(locationOf(await page.loader(loaderArgs(PATH, PARAMS)))).toBe(
      `${QUICK_EDITS}/5`,
    );
  });

  it("finds nothing at the address of no app", async () => {
    apiClient.useCase.findQuickEdits.mockRejectedValue(makeApiError(404));
    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it.each([
    [QuickEditStatus.WAITING, `${QUICK_EDITS}/5`],
    // Somebody was very fast.
    [QuickEditStatus.DISCARDED, QUICK_EDITS],
  ])("starts it, and opens it if it is %s", async (status, location) => {
    apiClient.useCase.startQuickEdit.mockResolvedValue({ run_ref_id: "9" });
    findOne(status);

    const result = await page.action(
      actionArgs(PATH, { wish: "Count twice" }, PARAMS),
    );

    expect(locationOf(result)).toBe(location);
    expect(apiClient.useCase.startQuickEdit).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      app_ref_id: "3",
      wish: "Count twice",
    });
  });

  it("says what is wrong with it", async () => {
    apiClient.useCase.startQuickEdit.mockRejectedValue(
      makeApiError(
        422,
        validationErrorBody("wish", "Expected you to say something"),
      ),
    );
    const result = await page.action(actionArgs(PATH, { wish: "" }, PARAMS));
    expect(result).toMatchObject({
      fieldErrors: { "/wish": "Expected you to say something" },
    });
  });

  it("keeps what somebody is writing", () => {
    expect(page.shouldRevalidate()).toBe(false);
  });
});

describe("the page that asks what should change", () => {
  it("posts it", async () => {
    const posts = recordPosts();
    const { user } = renderRoute(page, {
      path: PATH,
      action: posts.action,
      wrapper: signedInPage(),
    });

    await user.type(
      await screen.findByLabelText("What should change?"),
      "Count twice",
    );
    await user.click(screen.getByRole("button", { name: "Start" }));

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "start", wish: "Count twice" });
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with starting a quick edit.",
  });
});
