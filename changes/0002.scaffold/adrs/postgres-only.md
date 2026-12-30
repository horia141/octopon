# ADR: Postgres only, and tests start their own

## Status

Accepted (2026-12-30).

## Context

Thrive runs on SQLite too, so that people can host it themselves with little effort. That costs
it a second implementation of each repository and a second set of migrations. ThoughtForge is a
service with other parts around it, and is not meant to be run that way.

## Decision

- Postgres is the only database, for running and for tests.
- Each instance that runs locally has a Postgres of its own, in Docker.
- Tests start throwaway servers of their own, as the framework's do already, from the Postgres
  that mise installs. They do not use that of an instance.

## Consequences

- One implementation of each repository, and what is tested is what runs.
- Tests need no Docker, and cannot touch the data somebody works with.
- mise may build Postgres from source, which makes the first install slow. CI has to cache it.
- The instances and mise each name a version of Postgres. A check keeps the two the same.
