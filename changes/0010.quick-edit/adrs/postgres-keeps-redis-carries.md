# ADR: Postgres has what happened in a run, and Redis only carries it

## Status

Proposed.

## Context

An agent works for minutes or hours, and a request to the server takes seconds. What it says has to get to
any number of browsers at once, and what people say has to get to it. All of that has to survive that
any part stops. A worker may not reach the database.

Redis has streams, which are made for passing messages on in order. Postgres has everything else of ours.

## Decision

- The framework has a *run*, which knows nothing of agents or apps. A run has *commands*, which are what
  people told it, *events*, which are what it said, and *segments*, each the life of one worker. All of
  them are in Postgres.
- A command is saved with the request that gives it, and only then sent through Redis. If that fails, it
  is sent later.
- An event goes from the worker through Redis, and is saved by [the one program that looks after
  runs](one-program-looks-after-runs.md). It has a number, so saving it twice changes nothing.
- Everything between a worker and the server goes through two streams of its own in Redis, also the source
  of the app and what comes back. There is no folder that both can reach.
- The browser gets events through server-sent events, and says the number of the last one it has. What it
  missed comes from Postgres, and what is new from Redis. So any server process can serve it.
- Text as it is being written is only carried, and not saved. The whole text comes as an event after it.
- A stream to a browser ends after a minute and the browser asks again, which checks again whether
  that user is still in the organisation.
- What the agent needs to go on with a conversation later is saved too, and deleted once the quick edit
  is over.

## Consequences

- Losing Redis loses at most what was said since the last event was saved. The run goes on as if the
  worker went silent.
- A conversation is as easy to back up and delete as the rest.
- The output of a command can be huge. What is saved of it is cut off after some thousand characters,
  and says so.
- `redis` has to be there from now on. Until now nothing used it.
