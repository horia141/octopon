# ADR: Users and organisations are many to many

## Status

Accepted (2026-12-31).

## Context

In Thrive a user has exactly one workspace. The plan had one organisation per user, with several
users in each. People do work with several groups, though, and somebody who is invited to one
should not have to give up their own, or need a second account. Changing this later would touch
every use case and every address in the web UI.

## Decision

- A user can be in any number of organisations, also none.
- A membership connects the two, and has the role: `owner` or `member`. It belongs to the
  organisation.
- Signing up creates only a user. Creating an organisation is a separate step that can be
  repeated, and somebody who accepts an invite can skip it.
- An account without an organisation is a normal one, and is never cleared for that. Only one
  whose address was not verified is. This differs from Thrive, which clears those without a
  workspace.
- An app belongs to an organisation, and not to who created it.

## Consequences

- What is about the person, such as their name or the color scheme, is the same in all their
  organisations.
- Closing an account has to deal with each organisation that the user owns.
- `apps` only knows the id of an organisation. When one goes, its apps stay in the database and
  nobody can reach them, as there is no transaction across the two modules. Deleting them comes
  with closing an organisation.
