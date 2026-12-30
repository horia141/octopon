# ADR: Environments and instances, as in Thrive

## Status

Accepted (2026-12-30).

## Context

Several copies of ThoughtForge have to run on one machine, such as one for each branch somebody
works on. Later there is one that people use, and copies to try things in. Thrive names these
with a universe, an environment and an instance. A universe is there for those who host Thrive
themselves, which nobody does with ThoughtForge.

## Decision

- An **instance** is one running copy, with data of its own. An **environment** is what a group
  of them is for: `local`, `staging` or `production`. There are no universes.
- Every program is told its `ENV` and `INSTANCE`.
- What `run:srv` starts is always `local`. Tasks that can also reach a copy that is deployed get
  an `--environment`, once there is one.
- `--instance` names the instance, and without it that is `dev`. All it has is in
  `.build-cache/run/<instance>`: data, logs, settings and addresses.
- `dev` always has the same ports. Other instances get free ones at each start.
- pm2 runs the processes of an instance, and Postgres and Redis are among them, in Docker. They
  run for as long as `run:srv` does. Their data stays.

Different from Thrive:

- Names in pm2 and Docker start with `octopon`, such as `octopon:dev:webui`, and `dev` has other
  ports. pm2 has one list for the whole machine, and there a `dev:webui` of ThoughtForge would
  take the place of Thrive's.
- Only the same machine can reach Postgres and Redis. Thrive's Postgres listens to the network.

## Consequences

- Who knows how to run Thrive knows how to run ThoughtForge, and both can run at once.
- An instance can be thrown away without touching another.
- There is no Docker Compose. Each instance costs a Postgres and a Redis.
- Postgres does not run in the background when nothing else does.
