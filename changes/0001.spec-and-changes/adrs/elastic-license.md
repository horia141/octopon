# ADR: The code is under the Elastic License 2.0

## Status

Accepted (2026-12-30).

## Context

The repository is public. ThoughtForge starts from the framework of Thrive, which is under the
Elastic License 2.0 with CHM SQRT2 SRL as its owner, and fixes to the framework are to move
between the two.

## Decision

The repository has the same license and the same owner as Thrive.

## Consequences

- Code moves between the two without a question of licensing.
- Others can read, run, change and share the code, but not offer it as a hosted service.
- The GPL and AGPL do not allow the limits that this license adds, so nothing that
  ships may depend on such code. A new dependency needs its license looked at.
- This is about ThoughtForge itself. The apps that people make with it are theirs to license.
