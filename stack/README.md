# Stack

[`components.yaml`](components.yaml) lists the components and what they use. This file has what
is better said in words.

## How they fit together

```text
browser ── webui ── webapi-client ── webapi ── core ── Postgres
                                                │
                                            framework
desktop ── webui
mobile ─── webui
browser ── landing
```

- There is one server process. The parts of the product are modules in `core`, which call each
  other only through their public interfaces.
- The source of each app is a git repository in a folder of the server, next to the database. The two
  are backed up together.
- The work of an agent is a use case that lasts for minutes or days, which is a run. Postgres has the run,
  a folder next to the source of apps has what was said, and Redis only carries it. That folder is backed
  up with the other two (planned, 0010).
- An agent works in a container of its own, which `webapi-runs` starts. All that it gets and gives goes
  through Redis, and it has no way into the database (planned, 0010).
- A job that runs by the clock is a program of its own, which does its work and stops. pm2 starts
  it on a developer's machine.
- The desktop and mobile apps are wrappers around the web UI, and have only the pages for when it is not
  there. Those are in `shell`, which both build from.
- The framework never names or imports anything of ThoughtForge.

## Development

mise installs the tools and runs the tasks. uv manages the Python packages, and pnpm the
TypeScript ones.

On a developer's machine, ThoughtForge runs as an instance: a copy with data of its own, of which
there can be several at once. pm2 runs its processes, with Postgres and Redis in Docker, and only
the same machine can reach those two.
