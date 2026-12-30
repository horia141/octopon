# ADR: Work moves in changes, and approval updates the spec

## Status

Accepted (2026-12-30).

## Context

The Anvil has the user approve the documents of a change, and then one run of the agent updates
the spec and writes the code. So what was approved is not in the spec until the code is there,
and if the build is given up, it never is. It also:

- keeps ADRs in the folder of the change for projects, but in `docs/adrs` for itself,
- drops a change by deleting its folder, after which the next one can get the same number,
- says that a document edited after its approval has to be approved again, but does not check
  that.

## Decision

- Every piece of work has a folder in `changes`, with the steps and statuses in its
  [README](../../changes/README.md).
- Approval updates `spec`, `stack`, `design` and `legal`, before any code. What is not built is
  marked as such ([ADR](description-next-to-code.md)).
- ADRs are only in the folder of the change that made the decision, in `adrs`, and are `Proposed`
  until the change is approved. All decisions are the sum of those: there is no separate folder
  or list of them.
- A change that is turned down is `rejected`, and its folder stays.
- `change.yaml` has the checksums of what was approved, so that an edit after that shows.

## Consequences

- A decision is next to what was asked and approved with it. To find all of them, look for
  `changes/*/adrs/*.md`. A decision that replaces another says so in the status of the old one,
  in the folder of an earlier change.
- Code can be compared with a spec that was there before it.
- The spec can be ahead of the code for a long time. The status is what keeps that honest.
- Until there is tooling, whoever makes the change checks the checksums and statuses.
- The templates that apps start from are to follow the same patterns.
