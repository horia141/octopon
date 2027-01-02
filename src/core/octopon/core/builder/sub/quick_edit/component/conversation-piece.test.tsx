import {
  AgentQuestion,
  AgentToolUse,
  RunCommandKind,
  RunCommandStatus,
} from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ConversationPieceView } from "#/core/builder/sub/quick_edit/component/conversation-piece";
import type { ConversationPiece } from "#/core/builder/sub/quick_edit/conversation";
import { aMessage } from "#/core/builder/sub/quick_edit/testing/quick-edit";
import { renderWithProviders } from "#/core/testing/render";

function show(piece: ConversationPiece, openQuestionId?: string) {
  const onAnswer = vi.fn();
  const rendered = renderWithProviders(
    <ConversationPieceView
      piece={piece}
      address="/quick-edits/5"
      openQuestionId={openQuestionId}
      onAnswer={onAnswer}
      inputsEnabled
    />,
  );
  return { onAnswer, ...rendered };
}

describe("one thing in a conversation", () => {
  const { WAITING, TAKEN, DROPPED } = RunCommandStatus;
  const { START, SAY } = RunCommandKind;

  it.each([
    [START, WAITING, "AdaCount twice"],
    [SAY, WAITING, "AdaCount twiceNot read yet"],
    [SAY, TAKEN, "AdaCount twice"],
    [SAY, DROPPED, "AdaCount twiceNot read"],
  ])(
    "that a member said (%s) has their name, and when it is %s it is %s",
    async (kind, status, text) => {
      const { container } = show({
        kind: "message",
        key: "1",
        message: aMessage({ kind, status }),
      });
      expect(await screen.findByText("Count twice")).toBeVisible();
      expect(container).toHaveTextContent(text);
    },
  );

  it.each([
    [WAITING, "Ada asked it to stop"],
    [TAKEN, "Ada stopped it"],
  ])("can be that they stopped it, which is %s", async (status, text) => {
    const message = aMessage({ kind: RunCommandKind.STOP, text: "", status });
    show({ kind: "message", key: "1", message });
    expect(await screen.findByText(text)).toBeVisible();
  });

  it("that the agent said says if it was cut off", async () => {
    show({ kind: "said", key: "1", text: "So", cutOff: false });
    expect(await screen.findByText("So")).toBeVisible();
    expect(screen.queryByText(/cut off/u)).toBeNull();

    show({ kind: "said", key: "1", text: "And", cutOff: true });
    expect(await screen.findByText("It was cut off here")).toBeVisible();
  });

  it("can be what the agent did, or what went wrong", async () => {
    show({
      kind: "tool-uses",
      key: "1",
      toolUses: [
        {
          kind: AgentToolUse.kind.AGENT_TOOL_USE,
          eventId: "1-1",
          isGoingOn: true,
          tool_use_id: "a",
          tool: "Read",
          about: "README.md",
          failed: false,
          cut_off: false,
        },
      ],
    });
    expect(await screen.findByText("README.md")).toBeVisible();

    show({ kind: "note", key: "1", text: "It reached its limit" });
    expect(await screen.findByText("It reached its limit")).toBeVisible();
  });

  it("can be a question, with its choices for as long as it is open", async () => {
    const question = {
      kind: AgentQuestion.kind.AGENT_QUESTION,
      question_id: "a",
      text: "Which color?",
      choices: ["Red", "Blue"],
    };
    const { onAnswer, user, unmount } = show(
      { kind: "question", key: "1", question },
      "a",
    );
    await user.click(await screen.findByRole("button", { name: "Blue" }));
    expect(onAnswer).toHaveBeenCalledWith("Blue");
    unmount();

    show({ kind: "question", key: "1", question }, "b");
    expect(await screen.findByText("Which color?")).toBeVisible();
    expect(screen.queryByRole("button")).toBeNull();
  });
});
