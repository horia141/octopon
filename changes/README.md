# Changes

Each piece of work on ThoughtForge is a change, with a folder here: `000x.name`. The spec says
what the product is, and the changes how it got there.

[The plan](plan.md) has what comes next, and what is left for later.

## What a change has

| File | What it is | When |
| --- | --- | --- |
| `change.yaml` | The status, and what was approved | Always |
| `brief.md` | What was asked, in the words of whoever asked | Always |
| `prd.md` | Why, and what changes in `spec`, `stack` and `legal` | Always. A small change needs a few lines |
| `design.md` | What changes in `design` | If it is about how things look |
| `adrs/<name>.md` | A decision: its status, context, decision and consequences | One for each decision that somebody would ask "why?" about |

ADRs are only here, with the change that made the decision. All decisions are the sum of those in
the changes: `changes/*/adrs/*.md`. An ADR is known by its change and its name, such as
`0001/elastic-license`.

## How it goes

1. **Draft.** Write the brief and the documents. New ADRs are `Proposed`. Nothing else changes
   yet.
2. **Approve.** The owner approves all of it, or says what should be different. On approval:
   - the ADRs become `Accepted`,
   - `spec`, `stack`, `design` and `legal` get their new text, with a [status](#status-of-an-element),
   - `change.yaml` records the date and the checksums of what was approved.
3. **Build.** In one pull request or several. Each marks what it finishes as `built`.
4. **Done.** Once spec, stack, design, legal and code agree.

## Status of a change

| Status | Meaning |
| --- | --- |
| `draft` | Being worked out |
| `approved` | Settled, and not all built |
| `done` | Built |
| `rejected` | Turned down. The folder stays, so that its number is not used again |

If something was approved and its build is then turned down, the change stays `approved`, and
the spec keeps saying `planned`. Dropping it from the spec is another change.

A `change.yaml` looks like this:

```yaml
status: approved
approved:
  on: 2026-12-30
  documents:
    prd.md: <sha256>
    adrs/work-moves-in-changes.md: <sha256>
```

The checksums are of the files as approved. Before building, check that they still match. If
one does not, it has to be approved again. Once a change is done, its ADRs can still get a note
that another replaced them, and the rest stays as it is.

## Status of an element

An element is a file in `spec/features`, `spec/concepts` or `design`, or a component in
`stack/components.yaml`. Files say it at their top, and components in a field of their own:

```yaml
status: planned
change: "0002"
```

| Status | Meaning |
| --- | --- |
| `planned` | Approved, and not built yet |
| `changing` | Built, but the text is ahead of the code: a change to it is approved and not built |
| `built` | The code does this. It needs no `change` |

- With `changing`, the file has the new text, and git has the old one. If the change takes the
  element out, the file says so, and goes when the code does.
- An element is in one unfinished change at a time.
- The `README.md` files are about the whole, and have no status. A rule or a kind of user in one
  that is not there yet ends with `(planned, 0002)`.

## Numbers

A change takes the number after the highest there is. If two branches take the same one, the
second to be merged gets a new one.
