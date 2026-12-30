# Spec and changes

ThoughtForge gets a description of itself and a way to change it, before it gets any code.

## What the review of the Anvil found

| Problem | What we do instead |
| --- | --- |
| The run that writes the code also updates the spec | Approval updates the spec, and then the build starts |
| The spec says both what should be true and what is true now | It says what should be true, and each element has a status |
| ADRs are in two places | Only in the folder of the change that made the decision |
| There is no status for a change that was turned down, and its number can be used again | `rejected`, and the folder stays |
| Documents can be edited after approval without anybody noticing | `change.yaml` has their checksums |
| The Anvil has no `changes` or `legal` of its own | We have both from the start |

## What changes

- **`spec`, `stack`, `design`:** the folders, with what goes where. They say nothing about the
  product yet, except for what it is in a sentence.
- **`legal`:** the license and its owner.
- **`changes`:** the folder, with how a change goes, the statuses, and the ADRs of each.
- **`AGENTS.md`:** where things are, and the rules for working on a change.

## Decisions

- [The product is described next to its code](adrs/description-next-to-code.md).
- [Work moves in changes, and approval updates the spec](adrs/work-moves-in-changes.md).
- [The code is under the Elastic License 2.0](adrs/elastic-license.md).

## Not in here

- Checks that the statuses and checksums are right. They come with the tooling.
- The templates that apps start from.
