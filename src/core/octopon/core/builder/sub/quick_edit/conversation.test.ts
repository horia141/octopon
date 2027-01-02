import {
  QuickEditStatus,
  RunCommandKind,
  RunCommandStatus,
} from "@octopon/webapi-client";
import { describe, expect, it } from "vitest";

import {
  lastQuestionOf,
  piecesOf,
  planOf,
  startConversation,
  withNews,
} from "#/core/builder/sub/quick_edit/conversation";
import {
  aMessage,
  aQuickEdit,
  anEvent,
  someEvents,
  theNews,
} from "#/core/builder/sub/quick_edit/testing/quick-edit";

const writing = (text: string) => ({ kind: "agent-writing", text });
const said = (text: string, cut_off = false) => ({
  kind: "agent-said",
  text,
  cut_off,
});
const taken = (number: number) => ({
  kind: "run-command-changed",
  number,
  status: RunCommandStatus.TAKEN,
});
const used = (tool_use_id: string, output: string | null = null) => ({
  kind: "agent-tool-use",
  tool_use_id,
  tool: "Read",
  about: `${tool_use_id}.md`,
  output,
  failed: false,
  cut_off: false,
});
const ended = (end: string, problem = "") => ({
  kind: "run-turn-ended",
  outcome: { end, problem, cost_usd: 1 },
});
const asked = (question_id: string) => ({
  kind: "agent-question",
  question_id,
  text: "Which?",
  choices: [],
});

/** The pieces in short, such as "message 1" or "said Hello". */
function inShort(pieces: ReturnType<typeof piecesOf>): string[] {
  return pieces.map((piece) => {
    switch (piece.kind) {
      case "message":
        return `message ${piece.message.number}`;
      case "said":
        return `said ${piece.text}${piece.cutOff ? " (cut off)" : ""}`;
      case "question":
        return `question ${piece.question.question_id}`;
      case "note":
        return `note ${piece.text}`;
      case "tool-uses":
        return `used ${piece.toolUses
          .map(
            (it) =>
              `${it.tool_use_id}=${it.isGoingOn ? "…" : (it.output ?? "stopped")}`,
          )
          .join(" ")}`;
    }
  });
}

describe("the news of a conversation", () => {
  const start = startConversation(
    theNews({ events: someEvents(taken(1), writing("Hel")) }),
  );

  it("add to it, without what it knows already", () => {
    const next = withNews(start, {
      quick_edit: null,
      messages: null,
      events: [
        anEvent("1-2", writing("Hel")),
        anEvent("1-3", writing("lo")),
        anEvent("1-10", writing("!")),
      ],
      through: "1-10",
    });

    expect(next.writing).toBe("Hello!");
    expect(next.through).toBe("1-10");
    expect(next.quickEdit).toBe(start.quickEdit);
    expect(next.messages).toBe(start.messages);
    expect(withNews(next, theNews()).through).toBe("1-10");
  });

  it("change how far it is, unless they are older", () => {
    const ready = aQuickEdit({ version: 2, status: QuickEditStatus.READY });
    const next = withNews(
      start,
      theNews({ quick_edit: ready, messages: [aMessage(), aMessage()] }),
    );
    expect(next.quickEdit).toBe(ready);
    expect(next.messages).toHaveLength(2);

    const same = withNews(next, theNews());
    expect(same.quickEdit).toBe(ready);
    expect(same.messages).toHaveLength(2);
  });

  it.each([
    ["it said all of it", anEvent("1-3", said("Hello"))],
    ["it is done", anEvent("1-3", ended("stopped"))],
    ["another worker goes on", anEvent("2-1", taken(2))],
  ])("drop what it was writing once %s", (_name, event) => {
    const next = withNews(start, {
      quick_edit: null,
      messages: null,
      events: [event],
      through: event.event_id,
    });
    expect(next.writing).toBe("");
  });

  it("drop nothing because of other things that happen", () => {
    const next = withNews(start, {
      quick_edit: null,
      messages: null,
      events: [anEvent("1-3", taken(2))],
      through: "1-3",
    });
    expect(next.writing).toBe("Hel");
  });
});

describe("what is under each other in a conversation", () => {
  const piecesIn = (news: Parameters<typeof theNews>[0]) =>
    inShort(piecesOf(startConversation(theNews(news))));

  it("is in the order that the agent knew of it", () => {
    expect(
      piecesIn({
        messages: [
          aMessage(),
          aMessage({ number: 2, kind: RunCommandKind.SAY }),
          aMessage({
            number: 3,
            kind: RunCommandKind.SAY,
            status: RunCommandStatus.WAITING,
          }),
        ],
        events: someEvents(
          taken(1),
          said("Hello"),
          asked("a"),
          said("So", true),
          taken(2),
          // Said again, by the worker that took over.
          taken(2),
          // Nobody said this.
          taken(9),
          { kind: "run-worker-sign", leaving: false },
          writing("And"),
        ),
      }),
    ).toEqual([
      "message 1",
      "said Hello",
      "question a",
      "said So (cut off)",
      "message 2",
      "said And",
      "message 3",
    ]);
  });

  it("has what it did in a row together, each of it once", () => {
    expect(
      piecesIn({
        events: someEvents(
          used("a"),
          used("b"),
          used("a", "1"),
          said("Hm"),
          used("b", ""),
          used("c"),
        ),
      }),
    ).toEqual(["message 1", "used a=1 b=", "said Hm", "used c=…"]);
  });

  it("knows that what was stopped does not go on", () => {
    expect(
      piecesIn({ events: someEvents(used("a"), ended("stopped")) }),
    ).toEqual(["message 1", "used a=stopped"]);
    expect(
      piecesIn({
        events: [anEvent("1-1", used("a")), anEvent("2-1", used("a"))],
      }),
    ).toEqual(["message 1", "used a=stopped a=…"]);
  });

  it("has what no worker heard of where it was said, and no stop too late", () => {
    const at = (second: string) => `2027-01-30T21:30:${second}Z`;
    expect(
      piecesIn({
        messages: [
          aMessage({
            number: 2,
            kind: RunCommandKind.SAY,
            said_at: at("01.5"),
            status: RunCommandStatus.DROPPED,
          }),
          aMessage({
            number: 3,
            kind: RunCommandKind.SAY,
            said_at: at("30"),
            status: RunCommandStatus.DROPPED,
          }),
          aMessage({
            number: 4,
            kind: RunCommandKind.STOP,
            status: RunCommandStatus.DROPPED,
          }),
        ],
        events: someEvents(said("One"), said("Two")),
      }),
    ).toEqual(["said One", "message 2", "said Two", "message 3"]);
  });

  it("says why it did not go on", () => {
    expect(piecesIn({ events: someEvents(ended("at-limit")) })).toContain(
      "note It reached its limit",
    );
    expect(piecesIn({ events: someEvents(ended("done")) })).toEqual([
      "message 1",
    ]);

    const failed = aQuickEdit({
      status: QuickEditStatus.FAILED,
      problem: "no key",
    });
    for (const events of [[], someEvents(ended("failed", "no key"))]) {
      expect(piecesIn({ quick_edit: failed, events })).toEqual([
        "message 1",
        "note Something went wrong: no key",
      ]);
    }
  });
});

describe("what else there is in a conversation", () => {
  const conversationOf = (...events: object[]) =>
    startConversation(theNews({ events: someEvents(...events) }));
  const plan = (what: string) => ({
    kind: "agent-plan",
    steps: [{ what, started: true, done: false }],
  });

  it("is the last plan since it was done", () => {
    expect(
      planOf(conversationOf(plan("One"), plan("Two"), said("Hm"))),
    ).toMatchObject([{ what: "Two" }]);
    expect(planOf(conversationOf(plan("One"), ended("done")))).toEqual([]);
    expect(planOf(conversationOf())).toEqual([]);
  });

  it("is what it asked last", () => {
    expect(
      lastQuestionOf(conversationOf(asked("a"), asked("b"), said("Hm"))),
    ).toMatchObject({ question_id: "b" });
    expect(lastQuestionOf(conversationOf())).toBeUndefined();
  });
});
