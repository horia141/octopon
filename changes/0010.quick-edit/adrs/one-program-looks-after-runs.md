# ADR: One program looks after all runs

## Status

Proposed.

## Context

Somebody has to start workers, save what they say, take over their commits, and notice when one goes
silent. The server could do it, and a job by the clock could do the last part.

To start containers, a program has to be let into Docker. Whoever is in there can do anything on
the machine.

## Decision

- `webapi-runs` does all of it, and is always on. It takes no requests from outside. The server only saves
  what people ask for, and has no access to Docker.
- It has no state of its own. When it starts, it reads from Postgres which runs there are, and goes on with
  them. A worker does not notice that it was gone.
- A worker says every few seconds that it is there. After a minute of silence it counts as gone: it is
  stopped, and a new one starts from what was last finished. If that one goes silent in the same place, the
  run failed.
- The number of a segment goes with everything that its worker says. What an old worker still says is
  thrown away.
- A worker stays for ten minutes after it is done, as the next request often comes soon. Then it stops, and
  the next request starts a new one. That also goes for a question that nobody answers.
- How a worker is started is behind a port, `RunHost`. It is Docker, and for tests a plain process. Somewhere
  else it can be what that place has for containers.

## Consequences

- One more program that has to be up for quick edits to work. Everything else works without it.
- There is one of it. If there have to be more one day, a run has to belong to one of them.
- The pretending agent can run as a plain process. The real one cannot, and the config refuses it.
