import { type QuickEditSummary, QuickEditStatus } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { useFetcher } from "react-router";
import { describe, expect, it } from "vitest";

import { Composer } from "#/core/builder/sub/quick_edit/component/composer";
import { aQuickEdit } from "#/core/builder/sub/quick_edit/testing/quick-edit";
import type { ActionResult } from "#/core/infra/action-result";
import { aFieldError } from "#/core/infra/action-result";
import { renderWithProviders } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";

const ADDRESS = "/quick-edits/5";

function Page(props: { quickEdit: QuickEditSummary; questionId?: string }) {
  return (
    <Composer
      quickEdit={props.quickEdit}
      moreCostUsd={5}
      address={ADDRESS}
      fetcher={useFetcher<ActionResult<unknown>>()}
      questionId={props.questionId}
    />
  );
}

function show(
  others: Partial<QuickEditSummary>,
  options: { questionId?: string; answer?: unknown } = {},
) {
  const posts = recordPosts(options.answer);
  const rendered = renderWithProviders(
    <Page quickEdit={aQuickEdit(others)} questionId={options.questionId} />,
    { routes: [{ path: ADDRESS, action: posts.action }] },
  );
  return { posts, ...rendered };
}

const buttons = () =>
  screen.getAllByRole("button").map((button) => button.textContent);

describe("what can be said and done at the end", () => {
  const { WAITING, WORKING, ASKING, READY } = QuickEditStatus;
  const { STOPPED, AT_LIMIT, FAILED } = QuickEditStatus;

  it.each([
    [WAITING, null, ["Stop"]],
    [WORKING, "Say something while it works", ["Send", "Stop"]],
    [ASKING, "Answer something else", ["Answer", "Stop"]],
    [READY, "What else should change?", ["Accept", "Send", "Discard…"]],
    [STOPPED, "How should it go on?", ["Accept", "Send", "Discard…"]],
    [
      AT_LIMIT,
      "How should it go on?",
      ["Accept", "Go on, for up to $5.00 more", "Discard…"],
    ],
    [
      FAILED,
      "How should it go on?",
      ["Accept", "Send", "Try again", "Discard…"],
    ],
  ])("when it is %s", async (status, field, actions) => {
    show(
      { status, has_changes: true },
      { questionId: status === ASKING ? "a" : undefined },
    );
    await screen.findAllByRole("button");

    expect(buttons()).toEqual(actions);
    expect(screen.queryByRole("textbox")?.getAttribute("aria-label")).toBe(
      field ?? undefined,
    );
  });

  it("is not to accept it if nothing changed", async () => {
    show({ status: READY });
    await screen.findByRole("textbox");
    expect(buttons()).toEqual(["Send", "Discard…"]);
  });

  it("is to say something, which empties the field", async () => {
    const { user, posts } = show({ status: READY });
    const field = await screen.findByRole("textbox");
    expect(screen.getByRole("button", { name: "Send" })).toBeDisabled();

    await user.type(field, "In red");
    await user.click(screen.getByRole("button", { name: "Send" }));

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "say", text: "In red" });
    await expect.poll(() => screen.getByRole("textbox")).toHaveValue("");
  });

  it("is to send it without the mouse, if there is something to send", async () => {
    const { user, posts } = show({ status: READY });
    const field = await screen.findByRole("textbox");
    await user.type(field, "{Control>}{Enter}{/Control}");
    await user.type(field, "In{Enter}red{Meta>}{Enter}{/Meta}");

    await expect
      .poll(() => posts.all)
      .toEqual([{ intent: "say", text: "In\nred" }]);
  });

  it("is to answer a question with something else", async () => {
    const { user, posts } = show({ status: ASKING }, { questionId: "a" });
    await user.type(await screen.findByRole("textbox"), "Green");
    await user.click(screen.getByRole("button", { name: "Answer" }));

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "answer", questionId: "a", text: "Green" });
  });

  it.each([
    [WORKING, "Stop", "stop"],
    [READY, "Accept", "accept"],
    [AT_LIMIT, "Go on, for up to $5.00 more", "go-on"],
    [FAILED, "Try again", "try-again"],
  ])("when it is %s, is to %s", async (status, name, intent) => {
    const { user, posts } = show({ status, has_changes: true });
    await user.click(await screen.findByRole("button", { name }));
    await expect.poll(() => posts.last()).toEqual({ intent, text: "" });
  });

  it("is to discard it, which asks first", async () => {
    const { user, posts } = show({ status: READY });
    await user.click(await screen.findByRole("button", { name: "Discard…" }));
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    await expect
      .poll(() => screen.queryByRole("dialog"))
      .not.toBeInTheDocument();
    expect(posts.all).toEqual([]);

    await user.click(screen.getByRole("button", { name: "Discard…" }));
    await user.click(screen.getByRole("button", { name: "Discard" }));
    await expect.poll(() => posts.last()).toMatchObject({ intent: "discard" });
  });

  it("keeps what was written if it is refused, and says why", async () => {
    const { user } = show(
      { status: READY },
      { answer: aFieldError("/text", "Too much") },
    );
    await user.type(await screen.findByRole("textbox"), "In red");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("Too much")).toBeVisible();
    expect(screen.getByRole("textbox")).toHaveValue("In red");
  });
});
