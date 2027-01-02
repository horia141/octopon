import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { SourceContent } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/$appId/files/file";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const FILES = "/app/organisations/12/apps/3/files";
const PATH = `${FILES}/file/src/main.py`;
const PARAMS = { organisationId: "12", appId: "3" };
const FILE = {
  path: "src/main.py",
  size: 9,
  content: SourceContent.TEXT,
  text: "print(1)\n",
};

describe("opening a file", () => {
  it("loads it", async () => {
    apiClient.useCase.loadAppFile.mockResolvedValue({ file: FILE });

    expect(await page.loader(loaderArgs(PATH, PARAMS))).toEqual({
      organisationId: "12",
      appId: "3",
      file: FILE,
    });
    expect(apiClient.useCase.loadAppFile).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      app_ref_id: "3",
      path: "src/main.py",
    });
  });

  it("finds nothing at the address of no file", async () => {
    apiClient.useCase.loadAppFile.mockRejectedValue(makeApiError(404));

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it("is called by its name", () => {
    expect(page.handle.label({ loaderData: { file: FILE } } as never)).toBe(
      "main.py",
    );
    expect(page.handle.label({} as never)).toBe("File");
  });
});

describe("a file, shown", () => {
  it.each([
    ["its text", SourceContent.TEXT, "print(1)\n", "print(1)"],
    ["that it is empty", SourceContent.TEXT, "", "This file is empty."],
    ["that it is no text", SourceContent.NOT_TEXT, "", /is not text/u],
    ["that it is too long", SourceContent.TOO_LONG, "", /is too long/u],
  ])("has %s", async (_name, content, text, said) => {
    renderRoute(page, {
      path: PATH,
      loaderData: {
        organisationId: "12",
        appId: "3",
        file: { ...FILE, content, text },
      },
    });

    expect(await screen.findByText(said)).toBeVisible();
    // Back to the folder that it is in.
    expect(screen.getByRole("link", { name: "Close" })).toHaveAttribute(
      "href",
      `${FILES}/folder/src`,
    );
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the file.",
  });
});
