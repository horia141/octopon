# ADR: An app is saved first, and ready once it has its source

## Status

Accepted (2027-01-01).

## Context

An app is in the database and its source on a disk. Nothing can save both at once, and the server can
stop between the two.

## Decision

- An app is saved as `creating`, with its template and the random name of its repository. Then the
  repository is made, and then the app becomes `ready`.
- The repository is made under another name and then renamed, so it is never there by half.
- Making it again changes nothing if it is there. So anybody can try again, and a job does so every hour.
- Deleting goes the other way: first the app, and then its repository. What is left over if that fails is
  deleted once a day, as no app knows it.

## Consequences

- An app that is not ready is something that users can see. It can be renamed, archived and deleted.
- If a template changed between two tries, the app gets the version there is now, and knows that.
- An app is never deleted because something of ours failed.
