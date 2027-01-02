# Quick edit

An app has source that everybody in the organisation can look through, and nobody can change. With this,
a member says what should be different. An agent does it in a copy of the app, while whoever wants to can
watch. Then a member looks at what changed, asks for more, and accepts it or discards it.

This is the last step to the goal for now: somebody signs up, creates an app, and improves it together
with an agent.

## What changes in `spec`

### Quick edit, a new concept

A quick edit is one change to an app that an agent makes, and the conversation about it. It starts with
what a member asks for, and ends when a member accepts or discards it. Until then the app is as it was.

| It says | When |
| --- | --- |
| Waiting to start | As many agents are working as the instance allows |
| Working | The agent is at it |
| Has a question | It cannot go on without an answer |
| Ready | It is done with what was asked. Somebody can look at it, ask for more, accept or discard it |
| Paused | It was stopped, or reached its limit |
| Failed | Something went wrong. What it had finished before is there, and it can try again |
| Accepted, or Discarded | It is over, and can only be read |

### Quick edits, a new feature

- Every member can start one in an app that is ready and not archived, by saying what should change.
- An app has one open quick edit at a time. Who wants another one is shown the one that is open.
- It belongs to the app, and not to who started it. So every member can watch it, answer, ask for more,
  stop it, accept it or discard it. The conversation says who said what.
- While the agent works, the page shows what it says and does, as it happens. Closing the page
  changes nothing for the agent. Who comes back sees all that they missed, and then what happens next.
- The agent decides most things by itself. It asks when what was said can mean very different things.
  A question waits for as long as it takes.
- A member can also say something while it works. The agent takes it up after the step that it is at.
- Stopping takes effect in the middle of its work. What it did so far stays, and it can be told how to go
  on.
- Each time it is done, the page shows which files are different from the app as it is, and how.
- Accepting makes all of it one change in the history of the app, by the member who started it. It
  has what was asked, and that an agent made it.
- Discarding asks first, as it cannot be undone. The conversation stays, and the files do not.
- Each has a limit on what it may cost, and shows what it did cost so far. At the limit it pauses, and a
  member can let it go on for the same amount again. It can go a little over, as the cost of a step is only
  known after it.
- If the server or the agent stops halfway, the agent starts again from what it last finished, by itself.
- An instance without a key for a model has none of this, and the page of an app says so.

### The others

| What | How it changes |
| --- | --- |
| App, a concept | Its source changes only through quick edits |
| Apps | An app with an open quick edit cannot be archived. It has to be accepted or discarded first |
| App source | "Nobody can change them yet" goes. Files and History show the app as it is, and nothing of an open quick edit |
| Notifications | Whoever said something last in a quick edit is told when it is ready, has a question, is paused at its limit, or failed. Not while they have it open. A click opens it |

### New rules

- An app changes only when a member accepts a quick edit
- An app never has more than one open quick edit, also when two people start one at the same moment
- Nothing that an agent finished is lost because something of ours stopped
- An agent can reach only the app that it works on, and nothing else that is in ThoughtForge
- Whoever follows a run sees all of it, once and in order, however often they lose the connection

## What changes in `stack`

| What | How it changes |
| --- | --- |
| `framework` | Runs, in `framework/run`: a new kind of use case, for an agent that works for minutes or days, with all that is the same for each of them |
| `core` | The module `builder`, with quick edits. `AppSource` gets branches, and takes commits over |
| `webapi-gc` | Also deletes what is left of the runs of apps that are gone |
| `webapi` | Sends a run to the browser while it happens |
| `webapi-runs` | New, in `src/webapi/runs`. It is always on: it starts workers, records what they say, takes over their commits, and replaces those that went silent |
| `agent-worker` | New, in `src/agent-worker`. The container that a run is in, with the agent and its tools. It has the code of the core and no way into the database |
| `webui` | Passes a run on to the browser, as the browser does not talk to the server itself |
| `redis` | Gets its first use: it carries what a run and the server say to each other |
| Docker, external | Runs the workers |
| Anthropic, external | Has the model that the agent uses |

- `mise run run:srv` has an agent that only pretends, which needs no key and costs nothing.
  `--agent claude` has the real one. Its key goes in the `Config.project.secret` of `webapi-runs`.
- What agents say and remember is in files, in a folder that `RUNS_PATH` names. In an instance it is next to
  the source of apps, and `mise run run:db:clear` deletes it too.
- The model, the limit for each quick edit and how many can work at once are settings of the instance.
  The limit is 5 USD and the number 3, unless the instance says otherwise.
- Postgres and Redis of an instance get random passwords. Now the one of Postgres is `secret`, for all.
  On a Mac, a container can reach what runs on the machine, so a worker could get in with that.
- `mise run test:worker` builds the container and has the pretending agent work in it. In CI it only runs
  when something in there changed, as it takes long. The browser tests use the pretending agent without a
  container, so they need not wait for one.

## What changes in `design`

See [the design](design.md).

## What changes in `legal`

Nothing in the text. Two things for the owner to know:

- What somebody asks for, and the files of the app that the agent reads, go to Anthropic. The privacy policy
  has to say so, and is already on the list of what has to be there before anybody else uses ThoughtForge.
- The Agent SDK is under MIT, and its use is under the commercial terms of Anthropic.

## What the agent does

It is the session of the Anvil, which already works: the same instructions, limits and settings, changed for
somebody who is not in front of a terminal.

- It follows the `AGENTS.md` of the app, with one exception. That says that nothing is built before
  it is approved. In a quick edit, [accepting it is the approval](adrs/accepting-is-approving.md).
- It has to run the checks of the app before it says that it is done, and say so if they fail.
- It can run any command, without asking. The container is what holds it back, and not a question to
  somebody who may not know what the command does.
- It remembers the conversation for as long as the quick edit is open, and nothing of other ones.

## Where this differs from the build plan and the run design

- **One program records runs and looks after workers.** In the design the server records, and in the plan a
  job by the clock replaces silent workers. Starting containers needs access to Docker, which
  [the server should not have](adrs/one-program-looks-after-runs.md), and the two watch the same messages.
- **All that a worker gets comes through Redis.** In the design it loads what the agent remembers from an
  object store, with signed links. Ours is a folder on the disk for now, which has no such links.
- **The result is taken over each time the agent is done**, and not once at the end. A quick edit goes on
  after the first result.
- **Claude comes after the container.** Both have it run as a plain process first. It would be able to do
  anything on the machine of whoever tries it.
- **The agent never asks whether it may run a command.** The container holds it back. Questions about what
  somebody wants stay.
- **No rebase when accepting.** The app cannot have changed meanwhile, as only an open quick edit can do that
  and there is one at a time.

The rest is as they say, with all the rules of both.

## Tasks

Each is a pull request. From the fourth on it can be tried in the browser.

1. **Runs in the framework:** the new kind of use case, what is saved of a run, and the messages, in memory and
   in Redis. Tested with an agent that pretends: stopping, losing the connection, and getting a message twice.
2. **Following a run:** recording it, the stream to the browser, and the program that looks after runs, with
   the pretending agent as a plain process.
3. **Git:** quick edits themselves, giving a worker the app, taking over what it did on a branch, and
   accepting or discarding that.
4. **The pages:** the quick edits of an app, the conversation as it happens, and what changed.
5. **The container:** its image, what it can reach, and the passwords of Postgres and Redis.
6. **Claude in it:** the session from the Anvil, its questions, its cost, and going on later.
7. **When something stops:** silent workers, one that ignores a stop, a server that restarts, and containers
   left behind.
8. **Notifications:** the first ones with something to say.

## Done when

- A member asks for a change, watches it, stops it, tells it how to go on, closes the page, comes back,
  looks at what changed and accepts it. Then it is in Files and History.
- Killing the worker, the program that looks after runs, or the server, at any moment, loses nothing that
  the agent had finished, and the quick edit goes on by itself.
- Two server processes serve the same run, and a browser can go from one to the other without missing or
  repeating anything. A test does that.
- Two members who start one at the same moment get one quick edit.
- From inside a container, Postgres, the messages of another run and the source of another app cannot be
  read, and a place on the internet that is not on the list cannot be reached. A test tries.
- The owner has made a real change to an app of each template with it.

## Decisions

- [Work of an agent is a use case](adrs/agent-work-is-a-use-case.md).
- [We keep what happened in a run, and Redis only carries it](adrs/redis-only-carries.md).
- [One program looks after all runs](adrs/one-program-looks-after-runs.md).
- [Each run is in a container that can reach little](adrs/each-run-in-a-container.md).
- [Work comes back as a git bundle, and is accepted as one change](adrs/work-comes-back-as-a-bundle.md).
- [Accepting a quick edit is approving it](adrs/accepting-is-approving.md).

## Not in here

- Seeing or trying the app as it would be, before accepting. That is the live preview, which is next
- Saying something for after the agent is done. What is said while it works is taken up as soon as it can
- Several quick edits of one app at once
- Undoing one that was accepted, other than by asking for it in another
- Choosing the model or the limit for one quick edit, and a limit for a whole organisation
- Pictures and files in what somebody asks for
- Showing what the agent says as Markdown. It is asked to write plain text
- Keeping the model key away from the agent, which stays on the list of what has to be there before anybody
  else uses ThoughtForge
- Showing the progress of the use cases that there are already, which the run design has as a separate thing
- Changing the spec first and then the app from it, and plans with several agents
