# ADR: Only what Apple requires is kept

## Status

Proposed.

## Context

Google and Apple also give a refresh token, with which one can ask them again later. Thrive keeps
both, encrypted. A daily job for each uses them: that for Google takes over a new name or address,
and that for Apple checks that the token still works. When an account is closed, Apple wants apps to
give the token back.

## Decision

- Google's token is not asked for, and so not kept. A name and an address are taken once, at the
  first sign-in.
- Apple's is kept, encrypted, and used only to give it back when the account is closed. If that
  fails, `webapi-clear-abandoned-users` tries again for 30 days, as in Thrive.
- There are no daily jobs for the two.

## Consequences

- There is less to steal, one key less to look after, and there are two programs less to run.
- A name that somebody changed here is not changed back.
- Somebody who changes their address at Google keeps the old one here. Invites and admins know
  them by that one. Thrive changes it the day after.
- If we want something from Google later, such as files, people have to be asked for it then.
