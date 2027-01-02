# ADR: One program looks after all runs

## Status

Accepted (2027-01-02).

## Context

Somebody has to record what workers say, take over their commits, start them, and notice when one goes
silent. The server could do all of that.

To start containers, a program has to be let into Docker. Whoever is in there can do anything on the
machine. And the server takes requests from anybody.

## Decision

- `webapi-runs` does all of it, and is always on. It takes no requests from outside. The server only saves and
  sends what people ask for, follows runs for the browser, and has no access to Docker.
- It takes a run for a short while at a time, and again before that is over. So several of it can be up, each
  run has one at a time, and another one takes over if it stops.
- It has no state of its own. When it starts, it reads from Postgres which runs there are, and goes on with
  them. A worker does not notice that it was gone.
- A worker says every few seconds that it is there. After a minute of silence it counts as gone: it is
  stopped, and a new one starts from what was last finished. If that one goes silent in the same place, the
  run failed.
- A worker that ignores a stop for half a minute is killed.
- A worker stays for ten minutes after it is done, as the next request often comes soon. Then it stops, and
  the next request starts a new one. That also goes for a question that nobody answers.
- How a worker is started is behind a port, `RunHost`. It is Docker, and for tests a plain process. Somewhere
  else it can be what that place has for containers.

## Consequences

- One more program that has to be up for quick edits to work. Everything else works without it.
- The server can be restarted while agents work, which a developer does all the time.
- The pretending agent can run as a plain process. The real one cannot, and the config refuses it.
