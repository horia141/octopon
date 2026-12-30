# ADR: The framework is copied from Thrive, without SQLite

## Status

Accepted (2026-12-30).

## Context

`jupiter.framework` has use cases, entities, storage and services, and knows nothing of Thrive.
Publishing it as a package would have every change to it go through a release, while step D of
the plan still adds to it. What we don't use of it is dead code here, but the more a copy
differs, the harder it is to move a fix.

## Decision

- It is copied from Thrive at commit `0707e63`, to the same path and with the same name.
- Only SQLite is removed, with its tests ([ADR](postgres-only.md)). It is in modules
  of its own, except in the framework's test helpers.
- The rest stays, also what nothing uses yet, such as the app form for command lines. This is the
  one exception to deleting what is not used.
- Its README says which commit it is from, and gets updated when fixes move.
- The check that it names no product stays, and covers the words of both products.

## Consequences

- A fix to a file that both have can be applied as a patch in either direction.
- Fixes move by hand, and only when somebody thinks of it.
- Removing SQLite means that its test helpers differ from Thrive's.
