import type { SourceFileDiff } from "@octopon/webapi-client";
import { SourceContent, SourceFileChange } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { FileDiff } from "#/core/apps/sub/source/component/file-diff";
import { renderWithProviders } from "#/core/testing/render";

const FILE: SourceFileDiff = {
  path: "src/b.py",
  change: SourceFileChange.CHANGED,
  content: SourceContent.TEXT,
  lines: "@@ -1,2 +1,3 @@\n one\n-two\n+2\n+3",
};

describe("what a change did to a file", () => {
  it("has each line with its sign, and those that are alike together", () => {
    renderWithProviders(<FileDiff file={FILE} />);

    const lines = screen.getByRole("region", {
      name: "What changed in src/b.py",
    });
    expect([...lines.children].map((it) => it.textContent)).toEqual([
      "@@ -1,2 +1,3 @@\n",
      " one\n",
      "-two\n",
      "+2\n+3\n",
    ]);
  });

  it.each([
    [{ change: SourceFileChange.ADDED }, "src/b.py added"],
    [{ change: SourceFileChange.CHANGED }, "src/b.py changed"],
    [{ change: SourceFileChange.REMOVED }, "src/b.py removed"],
    [
      { change: SourceFileChange.MOVED, old_path: "a.py", lines: "" },
      "a.py → src/b.py moved",
    ],
  ])("says what happened to it: %j", (some, said) => {
    const { container } = renderWithProviders(
      <FileDiff file={{ ...FILE, ...some }} />,
    );

    expect(container.querySelector("summary")).toHaveTextContent(said);
  });

  it("has nothing more to say if only its place changed", () => {
    renderWithProviders(<FileDiff file={{ ...FILE, lines: "" }} />);

    expect(screen.queryByRole("region")).toBeNull();
  });

  it.each([
    [SourceContent.NOT_TEXT, /is not text/u],
    [SourceContent.TOO_LONG, /is too long/u],
  ])("says why it shows no lines: %s", (content, said) => {
    renderWithProviders(<FileDiff file={{ ...FILE, content, lines: "" }} />);

    expect(screen.getByText(said)).toBeVisible();
  });
});
