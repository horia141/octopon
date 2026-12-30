# ADR: The product is described next to its code

## Status

Accepted (2026-12-30).

## Context

ThoughtForge has people describe software, and agents build it from that. We want to build
ThoughtForge the same way, both to have that description and to find out what is wrong with the
method. The Anvil, its prototype, describes projects in four folders. Its instructions say both
that these say what should be true, and that they say what is true now. Once something is
approved and not built, only one of the two can hold.

## Decision

- The product is described in `spec`, `stack`, `design` and `legal`, at the root of the
  repository. Decisions are with the change that made them
  ([ADR](work-moves-in-changes.md)).
- They say what should be true. Each element has a status, `planned`, `changing` or `built`, that
  says whether the code is there yet.
- `spec` has a file for each feature and each concept. Users and rules are in its `README.md`.
  They get files of their own if they outgrow that.
- The components are in `stack/components.yaml`, so that tools can read them. Its format is not
  final.

## Consequences

- One can read off the description what is still to be built.
- Statuses have to be kept up to date, in the same pull request as the code.
- How ThoughtForge stores the spec of its users' apps is still open. This is about what the files
  in a repository look like.
