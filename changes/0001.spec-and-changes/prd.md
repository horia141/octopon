# Spec and changes

ThoughtForge gets a description of itself and a way to change it, before it gets any code.

## What the review of the Anvil found

| Problem | What we do instead |
| --- | --- |
| The run that writes the code also updates the spec | Approval updates the spec, and then the build starts |
| The spec says both what should be true and what is true now | It says what should be true, and each element has a status |
| ADRs are in two places | Only in `docs/adrs`, linked from the change |
| There is no status for a change that was turned down, and its number can be used again | `rejected`, and the folder stays |
| Documents can be edited after approval without anybody noticing | `change.yaml` has their checksums |
| The Anvil has no `changes` or `legal` of its own | We have both from the start |

## What changes

- **`spec`, `stack`, `design`:** the folders, with what goes where. They say nothing about the
  product yet, except for what it is in a sentence.
- **`legal`:** the license and its owner.
- **`changes`:** the folder, with how a change goes and the statuses.
- **`AGENTS.md`:** where things are, and the rules for working on a change.

## Decisions

- [ADR 0001](../../docs/adrs/0001.description-next-to-code.md): the product is described next to
  its code.
- [ADR 0002](../../docs/adrs/0002.work-moves-in-changes.md): work moves in changes, and approval
  updates the spec.
- [ADR 0003](../../docs/adrs/0003.elastic-license.md): the license.

## Not in here

- Checks that the statuses and checksums are right. They come with the tooling.
- The templates that apps start from.
