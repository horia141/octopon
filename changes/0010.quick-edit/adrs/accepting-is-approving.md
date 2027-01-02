# ADR: Accepting a quick edit is approving it

## Status

Accepted (2027-01-02).

## Context

The apps that are made here work as ThoughtForge itself does: every piece of work is a change with a folder
in `changes`, and nothing is built before its documents are approved. That is right for a large change. For
"make the title blue" it would mean approving a document first, which is what a quick edit is there to avoid.

Without any record, the spec of the app would stop being true, and nobody could tell why something is as
it is.

## Decision

- The agent builds at once. Looking at the result and accepting it is the approval.
- It still makes a change in `changes`: what was asked in the words of who asked, and a `prd.md` of a few
  lines. It writes an ADR only for a decision that somebody would ask about.
- It brings `spec`, `stack`, `design` and `legal` up to date in the same work, and marks the change as
  `done`, with the day.
- One quick edit has one such folder, which it updates when more is asked for.
- The `AGENTS.md` of the templates stays as it is. The agent is told of this exception when it starts, so
  that it holds only for quick edits.

## Consequences

- Every accepted quick edit leaves an app whose spec says what it does.
- Documents are seen with the rest of what changed, and not before. Somebody who wants to settle them
  first has to wait for changing an app through its spec, which comes later.
- It costs a bit more for a tiny change.
