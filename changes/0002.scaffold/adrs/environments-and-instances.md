# ADR: Universes, environments and instances, as in Thrive

## Status

Accepted (2026-12-30).

## Context

Several copies of ThoughtForge have to run on one machine, such as one for each branch somebody
works on. Later there is one that people use, and copies to try things in. Thrive names these
with a universe, an environment and an instance. Universes are there because others can host
Thrive themselves. Nobody does that with ThoughtForge yet, but it may be useful, and every
program and name that leaves it out would have to change then.

## Decision

- A **universe** is ThoughtForge as one organisation runs it. It shares nothing with another.
  `dev` is a developer's machine, and `thoughtforge` is the one that we host. If others host
  their own, each is a universe too, named after its domain.
- A universe has **environments**, which say what a group of copies is for: `local`, `staging` or
  `production`. `dev` only has `local`, and `thoughtforge` has the other two.
- An environment has **instances**. Each is one running copy, with data of its own.
- Every program is told its `UNIVERSE`, `ENV` and `INSTANCE`.
- What `run:srv` starts is always `local`, in `dev`. Tasks that can also reach a copy that is
  deployed get a `--universe` and an `--environment`, once there is one.
- `--instance` names the instance, and without it that is `dev`. All it has is in
  `.build-cache/run/<instance>`: data, logs, settings and addresses.
- The instance `dev` always has the same ports. Others get free ones at each start.
- pm2 runs the processes of an instance, and Postgres and Redis are among them, in Docker. They
  run for as long as `run:srv` does. Their data stays.

Different from Thrive:

- Names in pm2 and Docker start with `octopon`, such as `octopon:dev:webui`, and `dev` has other
  ports. pm2 has one list for the whole machine, and there a `dev:webui` of ThoughtForge would
  take the place of Thrive's.
- Nothing depends on the universe yet. In Thrive it also says how a copy is hosted, and with that
  who can sign up and what is for sale. That comes with the first thing that needs it.
- Only the same machine can reach Postgres and Redis. Thrive's Postgres listens to the network.

## Consequences

- Who knows how to run Thrive knows how to run ThoughtForge, and both can run at once.
- Hosting ThoughtForge somewhere else later needs a new name, and not a new concept.
- Until then, the universe is one more thing to pass along that does nothing.
- An instance can be thrown away without touching another.
- There is no Docker Compose. Each instance costs a Postgres and a Redis.
- Postgres does not run in the background when nothing else does.
