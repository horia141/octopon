import { AgentToolUse } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ToolUses } from "#/core/builder/sub/quick_edit/component/tool-uses";
import type { ToolUse } from "#/core/builder/sub/quick_edit/conversation";
import { renderWithProviders } from "#/core/testing/render";

function aToolUse(others: Partial<ToolUse> = {}): ToolUse {
  return {
    kind: AgentToolUse.kind.AGENT_TOOL_USE,
    eventId: "1-4",
    isGoingOn: false,
    tool_use_id: "a",
    tool: "Read",
    about: "README.md",
    output: "# Looms",
    failed: false,
    cut_off: false,
    ...others,
  };
}

describe("what the agent did", () => {
  function show(
    toolUses: ToolUse[],
    output: () => unknown = () => ({ output: "# Looms, all of it" }),
  ) {
    return renderWithProviders(
      <ToolUses toolUses={toolUses} address="/quick-edits/5" />,
      {
        routes: [{ path: "/quick-edits/5/outputs/1-4", loader: output }],
      },
    );
  }

  it.each([
    ["Read", "Read README.md"],
    ["Write", "Wrote README.md"],
    ["Edit", "Changed README.md"],
    ["Bash", "Ran README.md"],
    ["Glob", "Looked for README.md"],
    ["Grep", "Looked for README.md"],
    ["Weave", "Weave README.md"],
  ])("with %s is the line %s", async (tool, line) => {
    show([aToolUse({ tool })]);
    expect((await screen.findByRole("group")).firstChild).toHaveTextContent(
      line,
    );
  });

  it.each([
    [{}, "# Looms"],
    [{ output: "" }, "Nothing came out."],
    [{ output: null, isGoingOn: true }, "It is still at it."],
    [{ output: null }, "It was stopped before anything came out."],
  ])("opens to show what came out: %j", async (others, text) => {
    const { user } = show([aToolUse(others)]);
    await user.click(await screen.findByText("README.md"));
    expect(screen.getByText(text)).toBeVisible();
    expect(screen.queryByRole("button", { name: /all of it/u })).toBeNull();
  });

  it("says so if it did not work, and if it is about nothing", async () => {
    show([aToolUse({ tool: "Weave", about: "", failed: true })]);
    expect(await screen.findByText(/^Weave · it did not work/u)).toBeVisible();
  });

  it("loads all of something long if asked to", async () => {
    const { user } = show([aToolUse({ cut_off: true })]);
    await user.click(await screen.findByText("README.md"));
    await user.click(screen.getByRole("button", { name: "Show all of it" }));

    expect(await screen.findByText("# Looms, all of it")).toBeVisible();
    expect(screen.queryByRole("button")).toBeNull();
  });

  it("says why it cannot", async () => {
    const { user } = show([aToolUse({ cut_off: true })], () => ({
      theType: "some-error-no-data",
      globalError: "It is gone",
      fieldErrors: {},
    }));
    await user.click(await screen.findByText("README.md"));
    await user.click(screen.getByRole("button", { name: "Show all of it" }));

    expect(await screen.findByText("It is gone")).toBeVisible();
    expect(screen.getByText("# Looms")).toBeVisible();
  });

  it("folds into one line if it is many in a row", async () => {
    const many = ["a", "b", "c", "d"].map((id) =>
      aToolUse({ tool_use_id: id, about: id }),
    );
    const { user } = show(many);
    const line = await screen.findByText("4 steps");
    expect(screen.getByText("b")).not.toBeVisible();

    await user.click(line);
    expect(screen.getByText("b")).toBeVisible();
  });

  it("says in that line what it does now", async () => {
    show([
      ...["a", "b", "c"].map((id) => aToolUse({ tool_use_id: id })),
      aToolUse({
        tool_use_id: "d",
        tool: "Bash",
        about: "ls",
        output: null,
        isGoingOn: true,
      }),
    ]);
    expect(await screen.findByText(/^4 steps, now: Ran/u)).toBeVisible();
  });
});
