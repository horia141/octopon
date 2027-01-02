// Quick edits, and what is said and done in them, for tests.
import {
  type FollowQuickEditResult,
  type QuickEditMessage,
  QuickEditStatus,
  type QuickEditSummary,
  RunCommandKind,
  RunCommandStatus,
  type RunEvent,
} from "@octopon/webapi-client";

/** One that the agent works on, unless told otherwise. */
export function aQuickEdit(
  others: Partial<QuickEditSummary> = {},
): QuickEditSummary {
  return {
    version: 1,
    ref_id: "5",
    app_ref_id: "3",
    started_by: "Ada",
    created_time: "2027-01-30T21:30:00Z",
    wish: "Count twice",
    status: QuickEditStatus.WORKING,
    problem: null,
    has_changes: false,
    change_id: null,
    cost_usd: 0.5,
    cost_limit_usd: 5,
    ...others,
  };
}

/** Something that Ada said, which the agent knows of, unless told otherwise. */
export function aMessage(
  others: Partial<QuickEditMessage> = {},
): QuickEditMessage {
  return {
    number: 1,
    said_by: "Ada",
    said_at: "2027-01-30T21:30:00Z",
    kind: RunCommandKind.START,
    text: "Count twice",
    question_id: null,
    status: RunCommandStatus.TAKEN,
    ...others,
  };
}

/** The events, with the ids `1-1`, `1-2` and so on, and a second between them. */
export function someEvents(...all: object[]): RunEvent[] {
  return all.map((what, at) => anEvent(`1-${at + 1}`, what, at + 1));
}

export function anEvent(id: string, what: object, second = 1): RunEvent {
  return {
    event_id: id,
    time: `2027-01-30T21:30:${String(second).padStart(2, "0")}Z`,
    what: what as RunEvent["what"],
  };
}

/** All that there is when the page opens. */
export function theNews(
  others: Partial<FollowQuickEditResult> = {},
): FollowQuickEditResult {
  const events = others.events ?? [];
  return {
    quick_edit: aQuickEdit(),
    messages: [aMessage()],
    events,
    through: events.at(-1)?.event_id ?? null,
    ...others,
  };
}
