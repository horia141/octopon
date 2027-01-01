# ADR: Nobody looks after all the users of an instance

## Status

Proposed. Replaces [0003/instance-admins](../../0003.users-and-apps/adrs/instance-admins.md).

## Context

The first user of an instance is its admin, who sees all the accounts and can remove them. Next to the
owners of organisations it is a second way to look after people, and the two are easily mixed up.
Nobody has needed it.

## Decision

- There is no role on a user. What somebody may do comes only from the organisations they are in.
- The code for it goes, rather than only its pages. A role that nothing uses would still give the first
  user rules of their own, such as that they cannot close their account.

## Consequences

- It no longer matters who signs up first on an instance that is put online.
- An account that misuses ThoughtForge can only be removed in the database. Before others use
  ThoughtForge there has to be a better way, which need not be a page.
- Bringing admins back later takes a migration that says who they are.
