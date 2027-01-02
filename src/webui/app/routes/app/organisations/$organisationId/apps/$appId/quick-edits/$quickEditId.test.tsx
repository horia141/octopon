import {
  aQuickEdit,
  theNews,
} from "@octopon/core/builder/sub/quick_edit/testing/quick-edit";
import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { fakeEventSources } from "@octopon/core/testing/fake-event-source";
import { renderRoute } from "@octopon/core/testing/render";
import { actionArgs, loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import {
  QuickEditStatus,
  type QuickEditSummary,
  SourceContent,
  SourceFileChange,
} from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/$appId/quick-edits/$quickEditId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const APP_PATH = "/app/organisations/12/apps/3";
const PATH = `${APP_PATH}/quick-edits/5`;
const PARAMS = { organisationId: "12", appId: "3", quickEditId: "5" };
const ABOUT = { organisation_ref_id: "12", ref_id: "5" };
const FILE = {
  path: "README.md",
  change: SourceFileChange.ADDED,
  content: SourceContent.TEXT,
  lines: "+# Looms",
};

describe("opening a quick edit", () => {
  it("loads all of it", async () => {
    apiClient.useCase.loadQuickEdit.mockResolvedValue({
      quick_edit: aQuickEdit(),
      more_cost_usd: 5,
    });
    apiClient.useCase.followQuickEdit.mockResolvedValue(theNews());
    apiClient.useCase.loadQuickEditDiff.mockResolvedValue({ files: [FILE] });

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual({
      organisationId: "12",
      appId: "3",
      quick_edit: aQuickEdit(),
      moreCostUsd: 5,
      news: theNews(),
      files: [FILE],
    });
    expect(apiClient.useCase.followQuickEdit).toHaveBeenCalledWith({
      ...ABOUT,
      after: null,
    });
  });

  it("finds nothing at the address of none", async () => {
    await expect(
      page.loader(loaderArgs(PATH, { ...PARAMS, quickEditId: "nothing" })),
    ).rejects.toMatchObject({ status: 404 });
  });

  it("is called by what should change", () => {
    const loaderData = { quick_edit: aQuickEdit() };
    expect(page.handle.label({ loaderData } as never)).toBe("Count twice");
    expect(page.handle.label({} as never)).toBe("Quick edit");
  });
});

describe("what is said and done about a quick edit", () => {
  it.each([
    [{ intent: "say", text: "In red" }, "sayToQuickEdit", { text: "In red" }],
    [
      { intent: "answer", questionId: "a", text: "Red" },
      "answerQuickEdit",
      { question_id: "a", text: "Red" },
    ],
    [{ intent: "go-on", text: " " }, "goOnWithQuickEdit", { text: null }],
    [{ intent: "go-on", text: "So" }, "goOnWithQuickEdit", { text: "So" }],
    [{ intent: "try-again" }, "sayToQuickEdit", { text: "Try again" }],
    [{ intent: "stop" }, "stopQuickEdit", {}],
    [{ intent: "accept" }, "acceptQuickEdit", {}],
    [{ intent: "discard" }, "discardQuickEdit", {}],
  ] as const)("is passed on: %j", async (form, method, args) => {
    apiClient.useCase[method].mockResolvedValue(null as never);

    expect(await page.action(actionArgs(PATH, form, PARAMS))).toEqual({
      theType: "no-error-no-data",
    });
    expect(apiClient.useCase[method]).toHaveBeenCalledWith({
      ...ABOUT,
      ...args,
    });
  });

  it("can be too late", async () => {
    apiClient.useCase.stopQuickEdit.mockRejectedValue(makeApiError(404));
    await expect(
      page.action(actionArgs(PATH, { intent: "stop" }, PARAMS)),
    ).rejects.toMatchObject({ status: 404 });
  });
});

describe("a quick edit, shown", () => {
  beforeEach(() => {
    fakeEventSources();
    Element.prototype.scrollIntoView = vi.fn();
  });

  function show(others: Partial<QuickEditSummary>, files: unknown[]) {
    const quick_edit = aQuickEdit(others);
    renderRoute(page, {
      path: PATH,
      loaderData: {
        organisationId: "12",
        appId: "3",
        quick_edit,
        moreCostUsd: 5,
        news: theNews({ quick_edit }),
        files,
      },
      wrapper: signedInPage(),
    });
  }

  it("says how far it is, what it cost, what was said and what changed", async () => {
    show({ status: QuickEditStatus.READY }, [FILE]);

    expect(await screen.findByText("$0.50")).toHaveAttribute(
      "title",
      "What it cost so far, of at most $5.00",
    );
    expect(screen.getByTitle("How far it is")).toHaveTextContent("Ready");
    expect(screen.getByText("Conversation")).toBeVisible();
    expect(screen.getByText("Count twice")).toBeVisible();
    expect(screen.getByText("1 file")).toBeVisible();
    expect(screen.getByText("+# Looms")).toBeVisible();
    expect(screen.getByRole("link", { name: "Close" })).toHaveAttribute(
      "href",
      `${APP_PATH}/quick-edits`,
    );
  });

  it("counts the files", async () => {
    show({}, [FILE, { ...FILE, path: "other.md" }]);
    expect(await screen.findByText("2 files")).toBeVisible();
  });

  it.each([
    ["a".repeat(40), `${APP_PATH}/history/${"a".repeat(40)}`],
    // It is not in the app yet.
    [null, `${APP_PATH}/history`],
  ])("leads to its change once it is accepted: %s", async (change_id, href) => {
    show({ status: QuickEditStatus.ACCEPTED, change_id }, []);
    expect(
      await screen.findByRole("link", { name: "a change in its history" }),
    ).toHaveAttribute("href", href);
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the quick edit.",
  });
});
