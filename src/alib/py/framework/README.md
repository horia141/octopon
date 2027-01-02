# The framework

What use cases, entities, storage and services are built on. It knows nothing of the product
built on it, and a check in `tasks/_resources/check/conventions` holds it to that.

It is a copy of the framework of [Thrive](https://github.com/get-thriving/thrive), as it was at
commit `0707e63`, at the same path and with the same name.
[This ADR](../../../../changes/0002.scaffold/adrs/framework-copied-from-thrive.md) says why.

- SQLite is not in it, which also means that its tests run on Postgres alone.
- The ADRs that its comments give a number for, such as ADR 0027, are those of Thrive.
- A fix can move between the two as a patch, in either direction. Update the commit above once
  this copy has everything of a newer one.

## Runs

What an agent does is a use case too, an `AgentUseCase`, and this part is not from Thrive.
[This ADR](../../../../changes/0010.quick-edit/adrs/agent-work-is-a-use-case.md) says why.

| Part of `run` | What it is for |
| --- | --- |
| `agent_use_case.py` | What a product says of the work: how to start it, and what to do with what comes out |
| `run.py` and `command.py` | What is saved: how far a run is, and all that people told it |
| `message` | What the server and a worker tell each other |
| `bus` | How that gets there: within a process, or through Redis |
| `service` | Telling a run something, giving it to a worker, saving what that says, and following it |
| `runner` | What a worker does with its run |
| `keeper` | What looks after all runs, and starts their workers on a `RunHost` |
| `agent` | What every agent can do, Claude through the Claude Agent SDK, and one that only pretends |

What happened in a run is in the files of an `ObjectStore`, and the database knows which ones there are.
Who follows a run gets those first, and then what comes through the bus. Each event has a number that says
where it goes, so somebody who comes back says up to which one they have them.

A use case that gives more than one result is a `LoggedInStreamingUseCase`. Its command on the web API sends
them as server-sent events to whoever asks for `text/event-stream`, and only the first one to everybody else.

The tests use a Redis that is part of their process. To run them on a real one, which they
empty, say where it is: `TEST_REDIS_URL=redis://127.0.0.1:6379/0`.
