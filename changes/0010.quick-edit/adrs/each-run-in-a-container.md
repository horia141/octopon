# ADR: Each run is in a container that can reach little

## Status

Accepted (2027-01-02). It says how the [separate program that runs agents](../../0002.scaffold/adrs/one-server-with-modules.md)
is kept apart.

## Context

The agent runs commands that it makes up, and code that it downloads. It can also be talked into things by
what it reads. So we treat all that happens next to it as if a stranger did it.

It does need the internet, for the model and for the packages of an app.

## Decision

- Each worker has a container of its own, for one run, which is deleted when it ends. It has no
  folder of the machine, is not root, and has limits on memory, processors, processes and time.
- It gets a user of its own in Redis, which can only read and write the two streams of its run. It gets
  nothing to log in to Postgres or the server with.
- It gets to the internet only through a proxy next to it, which has a list of where to: the model, where
  packages come from, and GitHub. The list is a setting of the instance.
- Postgres and Redis get a random password for each instance. We do not count on the network alone, as what
  a container can reach on a machine differs between Linux and a Mac.
- The image has the tools of the templates at the versions that they use. What else an app needs is
  downloaded each time.
- **The model key is in the container, and the agent's shell can read it.** For now that is the key of
  the developer who runs the instance.
- What comes out of a container is never trusted: it is checked for its size and form, and shown as text.

## Consequences

- It is good enough for one's own apps on one's own machine, and not for strangers. Before those, the key
  has to get out of the container. The proxy could add it to the requests, which would do that. The sandbox of the Agent SDK can hide it from the shell too, if that runs inside of ours, which
  has to be tried.
- Until then it is wise to use a key that has a limit of its own.
- A container can still send what it knows to a place on the list, such as GitHub. What it knows is one app and
  that key.
- An app that needs something from another place cannot get it until the list has that. The agent says so.
- The first request after a pause is slow, as packages are downloaded again.
