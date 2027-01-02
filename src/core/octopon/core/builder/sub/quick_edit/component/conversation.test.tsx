import { QuickEditStatus } from "@octopon/webapi-client";
import { fireEvent, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { Conversation } from "#/core/builder/sub/quick_edit/component/conversation";
import { startConversation } from "#/core/builder/sub/quick_edit/conversation";
import {
  aQuickEdit,
  someEvents,
  theNews,
} from "#/core/builder/sub/quick_edit/testing/quick-edit";
import { renderWithProviders } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";

const ADDRESS = "/quick-edits/5";
const PLAN = {
  kind: "agent-plan",
  steps: [{ what: "Look around", started: true, done: false }],
};
const QUESTION = {
  kind: "agent-question",
  question_id: "a",
  text: "Which color?",
  choices: ["Red"],
};

describe("a conversation, shown", () => {
  beforeEach(() => {
    Element.prototype.scrollIntoView = vi.fn();
  });

  function show(status: QuickEditStatus, isConnected = true) {
    const posts = recordPosts();
    const conversation = startConversation(
      theNews({
        quick_edit: aQuickEdit({ status }),
        events: someEvents(PLAN, QUESTION),
      }),
    );
    const rendered = renderWithProviders(
      <div data-strata-scroll data-testid="column">
        <Conversation
          conversation={conversation}
          moreCostUsd={5}
          address={ADDRESS}
          isConnected={isConnected}
        />
      </div>,
      { routes: [{ path: ADDRESS, action: posts.action }] },
    );
    return { posts, ...rendered };
  }

  it("has what was said, the plan, and what to say next", async () => {
    show(QuickEditStatus.WORKING);

    expect(await screen.findByText("Count twice")).toBeVisible();
    expect(screen.getByText("Look around")).toBeVisible();
    expect(screen.getByRole("textbox")).toBeVisible();
    expect(screen.getByRole("status")).toHaveTextContent("Working");
    expect(screen.queryByRole("button", { name: "Red" })).toBeNull();
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("takes one of the choices as the answer", async () => {
    const { user, posts } = show(QuickEditStatus.ASKING);
    await user.click(await screen.findByRole("button", { name: "Red" }));
    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "answer", questionId: "a", text: "Red" });
  });

  it("can only be read once it is over", async () => {
    show(QuickEditStatus.DISCARDED);
    expect(await screen.findByText("Count twice")).toBeVisible();
    expect(screen.queryByRole("textbox")).toBeNull();
    expect(screen.queryByText("Look around")).toBeNull();
    expect(Element.prototype.scrollIntoView).not.toHaveBeenCalled();
  });

  it("says if what happens does not come in", async () => {
    show(QuickEditStatus.WORKING, false);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "It keeps trying",
    );
  });

  it("leads who scrolled up back to the end", async () => {
    const { user } = show(QuickEditStatus.WORKING);
    const end = (await screen.findByRole("status")).parentElement!;
    vi.spyOn(end, "getBoundingClientRect").mockReturnValue({
      bottom: 900,
    } as DOMRect);
    fireEvent.scroll(screen.getByTestId("column"));

    await user.click(await screen.findByRole("button", { name: "To the end" }));
    expect(end.scrollIntoView).toHaveBeenCalled();
    expect(screen.queryByRole("button", { name: "To the end" })).toBeNull();
  });
});
