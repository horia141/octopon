# Changes

Each piece of work on the app is a change, with a folder here: `000x.name`, as in `0001.first-page`. The
spec says what the app is, and the changes how it got there. There are none yet.

## What a change has

| File | What it is | When |
| --- | --- | --- |
| `change.yaml` | The status, and when it was approved | Always |
| `brief.md` | What was asked, in the words of whoever asked | Always |
| `prd.md` | Why, and what changes in `spec`, `stack` and `legal` | Always. A small change needs a few lines |
| `design.md` | What changes in `design` | If it is about how things look |
| `adrs/<name>.md` | A decision: its status, context, decision and consequences | One for each decision that somebody would ask "why?" about |

Decisions are only here, with the change that made them.

## How it goes

1. **Draft.** Write the brief and the documents. New ADRs are `Proposed`. Nothing else changes yet.
2. **Approve.** The owner approves all of it, or says what should be different. Then, before there is
   any code:
   - the ADRs become `Accepted`,
   - `spec`, `stack`, `design` and `legal` get their new text, with a [status](#status-of-an-element),
   - `change.yaml` gets the date.
3. **Build.** Mark what is finished as `built`.
4. **Done.** Once spec, stack, design, legal and code agree.

What was approved stays as it is. If it has to change, it has to be approved again.

## Status of a change

| Status | Meaning |
| --- | --- |
| `draft` | Being worked out |
| `approved` | Settled, and not all built |
| `done` | Built |
| `rejected` | Turned down. The folder stays, so that its number is not used again |

```yaml
status: approved
approved: 2027-01-31
```

## Status of an element

An element is a file in `spec/features`, `spec/concepts` or `design`, or a component in
`stack/components.yaml`. Files say it at their top, and components in a field of their own:

```yaml
status: planned
change: "0001"
```

| Status | Meaning |
| --- | --- |
| `planned` | Approved, and not built yet |
| `changing` | Built, but the text is ahead of the code: a change to it is approved and not built |
| `built` | The code does this. It needs no `change` |

The `README.md` files are about the whole, and have no status. Something in one that is not there yet ends
with `(planned, 0001)`.
