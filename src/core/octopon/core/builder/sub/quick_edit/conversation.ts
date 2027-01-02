// What is said and done in a quick edit, as the page shows it. It is put together from what
// the server has when the page opens, and then from each piece of news.
import {
  AgentPlan,
  type AgentPlanStep,
  AgentQuestion,
  AgentSaid,
  AgentToolUse,
  AgentTurnEnd,
  AgentWriting,
  type FollowQuickEditResult,
  type QuickEditMessage,
  type QuickEditSummary,
  RunCommandChanged,
  RunCommandKind,
  RunCommandStatus,
  type RunEvent,
  RunTurnEnded,
} from "@octopon/webapi-client";

export interface QuickEditConversation {
  quickEdit: QuickEditSummary;
  /** All that members said, in order. */
  messages: readonly QuickEditMessage[];
  /** What the agent said and did, in order, but for what it is writing now. */
  events: readonly RunEvent[];
  /** What the agent is writing, until it said all of it. */
  writing: string;
  /** The last event of which this knows. */
  through: string | null;
}

/** How a conversation starts, from the first news, which has all that there is. */
export function startConversation(
  news: FollowQuickEditResult,
): QuickEditConversation {
  return withNews(
    {
      quickEdit: news.quick_edit as QuickEditSummary,
      messages: news.messages as QuickEditMessage[],
      events: [],
      writing: "",
      through: null,
    },
    news,
  );
}

/**
 * The conversation with some news. They can have what it knows already, and be older than it, as
 * they come both from the page being loaded again and from following.
 */
export function withNews(
  conversation: QuickEditConversation,
  news: FollowQuickEditResult,
): QuickEditConversation {
  const { through } = conversation;
  const fresh = news.events.filter(
    (event) => through === null || isAfter(event.event_id, through),
  );
  const isNewer =
    !!news.quick_edit &&
    !!news.messages &&
    news.quick_edit.version >= conversation.quickEdit.version;

  const events = [...conversation.events];
  let { writing } = conversation;
  for (const event of fresh) {
    if (event.what.kind === AgentWriting.kind.AGENT_WRITING) {
      writing += event.what.text;
      continue;
    }
    if (
      event.what.kind === AgentSaid.kind.AGENT_SAID ||
      event.what.kind === RunTurnEnded.kind.RUN_TURN_ENDED ||
      // Another worker starts over, and never says what the one before was writing.
      workerOf(event) !== workerOf(events.at(-1) ?? event)
    ) {
      writing = "";
    }
    events.push(event);
  }

  return {
    quickEdit: isNewer
      ? (news.quick_edit as QuickEditSummary)
      : conversation.quickEdit,
    messages: isNewer
      ? (news.messages as QuickEditMessage[])
      : conversation.messages,
    events,
    writing,
    through: fresh.at(-1)?.event_id ?? through,
  };
}

/** Something that the agent did, with where to ask for all of what came out. */
export interface ToolUse extends AgentToolUse {
  eventId: string;
  /** Whether nothing came out yet, and still can. */
  isGoingOn: boolean;
}

/** What is under each other in a conversation. */
export type ConversationPiece =
  | { kind: "message"; key: string; message: QuickEditMessage }
  | { kind: "said"; key: string; text: string; cutOff: boolean }
  | { kind: "question"; key: string; question: AgentQuestion }
  | { kind: "tool-uses"; key: string; toolUses: ToolUse[] }
  // Something that is not said by anybody, such as what went wrong.
  | { kind: "note"; key: string; text: string };

/** All of it, in the order that the agent knew of it. What it did not read yet comes last. */
export function piecesOf(
  conversation: QuickEditConversation,
): ConversationPiece[] {
  const { quickEdit, events, writing } = conversation;
  // What came when the agent was just done stopped nothing.
  const messages = conversation.messages.filter(
    (it) =>
      it.kind !== RunCommandKind.STOP || it.status !== RunCommandStatus.DROPPED,
  );
  const pieces: ConversationPiece[] = [];
  // When each of them was, for what has no place among the events.
  const times: string[] = [];
  const placed = new Set<number>();
  const toolUses = new Map<string, { group: ToolUse[]; at: number }>();
  let worker: number | null = null;

  function add(piece: ConversationPiece, time: string) {
    pieces.push(piece);
    times.push(time);
  }

  /** What was not done by now never will be. */
  function stopToolUses() {
    for (const { group, at } of toolUses.values()) {
      group[at] = { ...group[at], isGoingOn: false };
    }
    toolUses.clear();
  }

  for (const event of events) {
    const { event_id: eventId, time, what } = event;
    if (worker !== null && worker !== workerOf(event)) {
      stopToolUses();
    }
    worker = workerOf(event);

    switch (what.kind) {
      case RunCommandChanged.kind.RUN_COMMAND_CHANGED: {
        const message = messages.find(({ number }) => number === what.number);
        if (message !== undefined && !placed.has(what.number)) {
          placed.add(what.number);
          add(messagePiece(message), time);
        }
        break;
      }

      case AgentSaid.kind.AGENT_SAID:
        add(
          {
            kind: "said",
            key: eventId,
            text: what.text,
            cutOff: what.cut_off,
          },
          time,
        );
        break;

      case AgentQuestion.kind.AGENT_QUESTION:
        add({ kind: "question", key: eventId, question: what }, time);
        break;

      case AgentToolUse.kind.AGENT_TOOL_USE: {
        const isGoingOn = what.output === null || what.output === undefined;
        const toolUse = { ...what, eventId, isGoingOn };
        // It comes once when it starts and once when it is done.
        const started = toolUses.get(what.tool_use_id);
        if (started !== undefined) {
          started.group[started.at] = toolUse;
          break;
        }
        const last = pieces.at(-1);
        const group = last?.kind === "tool-uses" ? last.toolUses : [];
        toolUses.set(what.tool_use_id, { group, at: group.length });
        group.push(toolUse);
        if (group.length === 1) {
          add({ kind: "tool-uses", key: eventId, toolUses: group }, time);
        }
        break;
      }

      case RunTurnEnded.kind.RUN_TURN_ENDED:
        stopToolUses();
        if (what.outcome.end === AgentTurnEnd.AT_LIMIT) {
          add(
            { kind: "note", key: eventId, text: "It reached its limit" },
            time,
          );
        } else if (what.outcome.end === AgentTurnEnd.FAILED) {
          add(
            { kind: "note", key: eventId, text: failure(what.outcome.problem) },
            time,
          );
        }
        break;

      default:
        break;
    }
  }

  const unread: ConversationPiece[] = [];
  for (const message of messages) {
    if (placed.has(message.number)) {
      continue;
    }
    if (message.status === RunCommandStatus.WAITING) {
      unread.push(messagePiece(message));
      continue;
    }
    // No worker heard of it, so only the time says where it goes.
    const after = times.findIndex(
      (time) => Date.parse(time) > Date.parse(message.said_at),
    );
    const at = after === -1 ? pieces.length : after;
    pieces.splice(at, 0, messagePiece(message));
    times.splice(at, 0, message.said_at);
  }

  if (writing !== "") {
    pieces.push({ kind: "said", key: "writing", text: writing, cutOff: false });
  }
  if (quickEdit.problem) {
    const text = failure(quickEdit.problem);
    // The agent may have said so itself.
    if (!pieces.some((it) => it.kind === "note" && it.text === text)) {
      pieces.push({ kind: "note", key: "problem", text });
    }
  }
  return [...pieces, ...unread];
}

/** What the agent is working through, if it said so since it was last done. */
export function planOf(conversation: QuickEditConversation): AgentPlanStep[] {
  for (const { what } of [...conversation.events].reverse()) {
    if (what.kind === RunTurnEnded.kind.RUN_TURN_ENDED) {
      break;
    }
    if (what.kind === AgentPlan.kind.AGENT_PLAN) {
      return what.steps;
    }
  }
  return [];
}

/** What the agent asked last, which is what it waits for while it has a question. */
export function lastQuestionOf(
  conversation: QuickEditConversation,
): AgentQuestion | undefined {
  return conversation.events
    .map(({ what }) => what)
    .filter((what) => what.kind === AgentQuestion.kind.AGENT_QUESTION)
    .at(-1);
}

function messagePiece(message: QuickEditMessage): ConversationPiece {
  return { kind: "message", key: `message-${message.number}`, message };
}

function failure(problem: string): string {
  return `Something went wrong: ${problem}`;
}

/** Which worker of the run an event is from. The ids are as in "2-15". */
function workerOf(event: { event_id: string }): number {
  return Number(event.event_id.split("-")[0]);
}

function isAfter(eventId: string, other: string): boolean {
  const [worker, number] = eventId.split("-").map(Number);
  const [otherWorker, otherNumber] = other.split("-").map(Number);
  return worker === otherWorker ? number > otherNumber : worker > otherWorker;
}
