# ADR: We keep what happened in a run, and Redis only carries it

## Status

Accepted (2027-01-02).

## Context

What an agent says has to get to any number of browsers at once, and what people say has to get to it. All of
that has to survive that any part stops. There can be several server processes, and a browser can come back to
another one. A worker may not reach the database.

An agent says a lot: each word as it is written, and the output of each command.

## Decision

### What is kept

- Postgres has the run, and the commands that people gave it, with when each was delivered. A command is
  saved with the request that gives it, and only then sent. One that no worker confirmed is sent again.
- What the agent says, its *events*, are in files that are only ever added to. A new one starts when the agent is
  done, at about 1 MB, or after a few seconds. Postgres has a row for each file, a *segment*, and not for each
  event. Long output is in a file of its own, and the event says which.
- What the agent needs to go on with a conversation is kept in the same way. It is deleted once the
  quick edit is over, and the events stay.
- The files are behind a port, `ObjectStore`, which is a folder on the disk for now.
- Text as it is being written is only carried. The whole of it comes as an event after it.

### How it gets there

- Each run has two streams in Redis, one in each direction. All that a worker and the server give each other
  goes through them, also the source of the app and what comes back.
- One worker owns a run at a time. Each new one gets the next number, its *epoch*, and what comes from an
  earlier one is thrown away.
- Each event has its epoch and a number in it. That is what a browser says it has last when it comes back. It
  gets what it missed from the files, and what is new from Redis, each once.
- The browser gets them through server-sent events, and sends what people say as plain requests. Any server
  process can serve any run.
- A worker keeps its events until it hears that they are saved, and sends them again if it has to. Redis keeps
  them until then too.
- A stream to a browser ends after a minute and the browser asks again, which checks again whether that user
  is still in the organisation.

## Consequences

- Losing Redis loses nothing, unless the worker stops at the same time. Then the last few seconds are gone.
- There is a third thing to back up, next to the database and the source of apps.
- Several parts have to agree on the numbers, which is most of what has to be tested.
- `redis` has to be there from now on. Until now nothing used it.
