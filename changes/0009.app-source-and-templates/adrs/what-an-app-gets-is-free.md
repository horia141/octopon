# ADR: What an app gets from a template is free of conditions

## Status

Accepted (2027-01-01). An exception to [0001/elastic-license](../../0001.spec-and-changes/adrs/elastic-license.md).

## Context

Every app starts with a copy of the files of a template. Under the Elastic License 2.0 the owner of an
app would have conditions from us on their own software, and would have to keep our notices in it.

## Decision

- What is in `templates` is under MIT No Attribution (MIT-0). It allows everything and asks for nothing.
- Everything else in the repository stays under the Elastic License 2.0.

## Consequences

- Others can use the templates too, also to compete with ThoughtForge. They are small, and not what it is
  about.
- The packages that a template uses have licenses of their own, and its `legal` says which.
