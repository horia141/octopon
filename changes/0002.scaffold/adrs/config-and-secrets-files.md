# ADR: Config and secrets files, as in Thrive

## Status

Accepted (2026-12-30).

## Context

Several programs in two languages, and the tasks, need to know the same things: the name of the
product, the environment, which version of Postgres. Each program also has settings of its own,
and some of those are keys that must not be in git, which is public. Thrive has files for this
that both languages and the shell can read.

## Decision

| File | In git | What it has |
| --- | --- | --- |
| `src/Config.global` | Yes | What is the same for every program, such as `ENV`, `INSTANCE` and `VERSION`. Later also which implementation of something is used, such as of sending email |
| `Config.project` in a package | Yes | What only that program needs, such as its port. A key is there with the value `FAKEFAKE` |
| `Config.project.secret` next to it | No | The real keys of that program. It wins over the file next to it |
| `secrets/Config.secrets` | No | The keys that tasks need, such as for deploying. `install` makes an empty one |

- They all have lines of `NAME=value`, which are read as environment variables. One that is set
  already wins over `Config.global` and `Config.project`, which is how `run:srv` and a deployment
  give theirs.
- Everything in `secrets` stays out of git, whatever it is called.
- `infra` gets a `Config.infra` of the same kind, once there is something to deploy.

## Consequences

- Somebody new can run everything without any key.
- What a program needs can be read in one place, keys included.
- The files have only text. Each program checks its own values when it starts.
