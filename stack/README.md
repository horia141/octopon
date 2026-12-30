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
  other only through their public interfaces. `(planned, 0002)`
- The framework never names or imports anything of ThoughtForge. `(planned, 0002)`

## Development

mise installs the tools and runs the tasks. uv manages the Python packages, and pnpm the
TypeScript ones.

Postgres and Redis run in Docker Compose, and can only be reached from the same machine.
