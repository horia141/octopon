import {
  QuickEditStatus,
  SourceContent,
  SourceFileChange,
} from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { WhatChanged } from "#/core/builder/sub/quick_edit/component/what-changed";
import { aQuickEdit } from "#/core/builder/sub/quick_edit/testing/quick-edit";
import { renderWithProviders } from "#/core/testing/render";

const FILE = {
  path: "README.md",
  change: SourceFileChange.ADDED,
  content: SourceContent.TEXT,
  lines: "+# Looms",
};

describe("what a quick edit changed", () => {
  function show(status: QuickEditStatus, files = [FILE]) {
    renderWithProviders(
      <WhatChanged
        quickEdit={aQuickEdit({ status })}
        files={files}
        history="/history/abc"
      />,
    );
  }

  it("is how each file is different", async () => {
    show(QuickEditStatus.READY);
    expect(await screen.findByText("+# Looms")).toBeVisible();
    expect(screen.queryByText(/as of when/u)).toBeNull();
  });

  it("says from when it is while the agent works", async () => {
    show(QuickEditStatus.WORKING, []);
    expect(await screen.findByText(/as of when it last/u)).toBeVisible();
    expect(screen.getByText(/Nothing is different/u)).toBeVisible();
  });

  it("leads to the change that it became", async () => {
    show(QuickEditStatus.ACCEPTED, []);
    expect(
      await screen.findByRole("link", { name: "a change in its history" }),
    ).toHaveAttribute("href", "/history/abc");
  });

  it("is nothing once it is discarded", async () => {
    show(QuickEditStatus.DISCARDED, []);
    expect(await screen.findByText(/was discarded/u)).toBeVisible();
  });
});
