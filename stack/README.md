# Stack

[`components.yaml`](components.yaml) lists the components and what they use. This file has what
is better said in words.

## How they fit together

```text
browser ── webui ── webapi-client ── webapi ── core ── Postgres
                                                │
                                            framework
browser ── landing
```

- There is one server process. The parts of the product are modules in `core`, which call each
  other only through their public interfaces.
- A job that runs by the clock is a program of its own, which does its work and stops. pm2 starts
  it on a developer's machine (planned, 0003)
- The framework never names or imports anything of ThoughtForge.

## Development

mise installs the tools and runs the tasks. uv manages the Python packages, and pnpm the
TypeScript ones.

On a developer's machine, ThoughtForge runs as an instance: a copy with data of its own, of which
there can be several at once. pm2 runs its processes, with Postgres and Redis in Docker, and only
the same machine can reach those two.
