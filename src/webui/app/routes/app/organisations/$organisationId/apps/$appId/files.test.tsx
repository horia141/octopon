import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/$appId/files";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const APP = "/app/organisations/12/apps/3";
const PATH = `${APP}/files`;
const PARAMS = { organisationId: "12", appId: "3" };

describe("opening a folder", () => {
  it.each([
    [PATH, ""],
    [`${PATH}/folder/src/a%20b`, "src/a b"],
    [`${PATH}/file/src/main.py`, "src"],
  ])("at %s loads “%s”", async (path, folder) => {
    apiClient.useCase.findAppFiles.mockResolvedValue({ entries: [] });

    expect(await page.loader(loaderArgs(path, PARAMS))).toEqual({
      organisationId: "12",
      appId: "3",
      folder,
      entries: [],
    });
    expect(apiClient.useCase.findAppFiles).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      app_ref_id: "3",
      folder,
    });
  });

  it("finds nothing at the address of no folder", async () => {
    apiClient.useCase.findAppFiles.mockRejectedValue(makeApiError(404));

    await expect(
      page.loader(loaderArgs(`${PATH}/folder/nowhere`, PARAMS)),
    ).rejects.toMatchObject({ status: 404 });
  });
});

describe("going on from a folder", () => {
  it.each([
    ["into another", "", "/folder/src", true],
    ["out of it", "/folder/src", "", true],
    ["to a file in it", "/folder/src", "/file/src/a.py", false],
    ["to a file somewhere else", "/folder/src", "/file/README.md", true],
  ])("%s loads the list again: %s to %s", (_name, from, to, again) => {
    expect(
      page.shouldRevalidate({
        currentUrl: new URL(`http://localhost${PATH}${from}`),
        nextUrl: new URL(`http://localhost${PATH}${to}`),
        currentParams: PARAMS,
        nextParams: PARAMS,
        defaultShouldRevalidate: false,
      } as never),
    ).toBe(again);
  });
});

describe("a folder, shown", () => {
  function show(
    folder: string,
    entries: { path: string; is_folder: boolean }[],
  ) {
    renderRoute(page, {
      path: PATH,
      loaderData: { organisationId: "12", appId: "3", folder, entries },
    });
  }

  it("leads to what is in it", async () => {
    show("src", [
      { path: "src/core", is_folder: true },
      { path: "src/a#1.py", is_folder: false },
    ]);

    expect(
      await screen.findByRole("link", { name: "Folder core" }),
    ).toHaveAttribute("href", `${PATH}/folder/src/core`);
    expect(screen.getByRole("link", { name: "File a#1.py" })).toHaveAttribute(
      "href",
      `${PATH}/file/src/a%231.py`,
    );
    expect(screen.getByRole("link", { name: "Top" })).toHaveAttribute(
      "href",
      PATH,
    );
    expect(screen.getByRole("link", { name: "Close" })).toHaveAttribute(
      "href",
      APP,
    );
  });

  it("says when there is nothing in the top one, which is in no other", async () => {
    show("", []);

    expect(
      await screen.findByText("There are no files here yet."),
    ).toBeVisible();
    expect(screen.queryByRole("navigation", { name: "Folder" })).toBeNull();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the folder.",
  });
});
