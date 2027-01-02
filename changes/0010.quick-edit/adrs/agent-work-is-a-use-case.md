# ADR: Work of an agent is a use case

## Status

Accepted (2027-01-02).

## Context

All that ThoughtForge does is a use case: one file with what it takes, what it gives, and who may do it. Each
lasts as long as a request, or as a job. An agent works for minutes, or for days with the breaks, and
people talk to it meanwhile. Quick edits are the first of these. Changing an app through its spec, and
plans, come later and work in the same way.

## Decision

- The framework gets another kind of use case, `AgentUseCase`. Each time it is executed is a *run*. No
  request lasts as long as one.
- What it does stays in one file, in parts that run in different places:

| Part | Where | What it does |
| --- | --- | --- |
| `prepare` | Server, in a transaction | Checks who asks, and works out what the agent gets |
| `options`, `first_prompt` | Container | How the agent is set up, and what it is told |
| `collect` | Container | What came out |
| `apply` | Server, in a transaction | Checks again, and writes that into the domain |

- Starting, saying something, stopping, answering and following are written once in the framework, for all of
  them.
- `collect` and `apply` happen each time the agent is done with what was asked. `apply` can happen twice for the
  same result, and the second time changes nothing.
- No transaction goes around all of a run.
- The log of what was done gets an entry when a run starts, and another when it ends.
- `core` has a base for it that is about an organisation, as for the other kinds.
- Accepting and discarding are plain use cases.

## Consequences

- The framework knows of agents, and of the Agent SDK. It still knows nothing of apps or quick edits.
- The container has the code of the core in it, as the parts of a use case are in one file. The code is
  public, and [what it may reach](each-run-in-a-container.md) does not come from the code.
- Who asked can have left the organisation by the time of `apply`. What the agent did is taken over all the
  same, as it belongs to the app.
