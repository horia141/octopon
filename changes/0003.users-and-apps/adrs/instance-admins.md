# ADR: An admin of the instance is not an owner

## Status

Accepted (2026-12-31). Replaced by
[0008/no-admin-of-the-instance](../../0008.no-admin/adrs/no-admin-of-the-instance.md).

## Context

Somebody has to look after the accounts of an instance. In Thrive this is a role on the user, and
it works only where people host Thrive themselves. ThoughtForge is a service that we run, so it
has to work there.

## Decision

- A user is `standard` or `admin` on the instance. This has nothing to do with being an owner or
  a member of an organisation.
- The first user of an instance becomes its admin. Admins can make others admins, and there is no
  way back.
- Admins see the name, address and state of each user, and the number of organisations they are
  in. They do not see which, or anything in them.
- Thrive's ways of hosting are not copied, nor its sign-up only for those invited to an instance.

## Consequences

- Whoever puts an instance online has to sign up before anybody else can reach it.
- An admin who needs to look into somebody's app has to be invited, like anybody.
