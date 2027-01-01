# ADR: Nobody looks after all the users of an instance

## Status

Accepted (2027-01-01). Replaces
[0003/instance-admins](../../0003.users-and-apps/adrs/instance-admins.md).

## Context

The first user of an instance was its admin, who saw all the accounts and could remove them. Thrive
has such a role for those who host it themselves: there, whoever runs the instance also decides who
may use it. ThoughtForge is a service that we run, for organisations whose owners look after their
own people.

## Decision

- There is no role on a user. What somebody may do comes only from the organisations they are in.
- The code for it goes, rather than only its pages. A role that nothing uses would still give the first
  user rules of their own, such as that they cannot close their account.

## Consequences

- It no longer matters who signs up first on an instance that is put online.
- We look after accounts in the database, such as one that misuses ThoughtForge.
- If people can host ThoughtForge themselves one day, an admin makes sense again. Bringing it back takes
  a migration that says who they are.
