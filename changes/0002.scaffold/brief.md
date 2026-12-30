# What was asked

From the build plan of 30 December 2026:

> **Step A: scaffold.** Everything runs and is tested, with almost nothing in it.
>
> 1. **Tooling.** `mise.toml`, task folders, linting, type checks, coverage, convention checks,
>    `AGENTS.md`, `README.md`.
> 2. **Local services.** Docker Compose for Postgres and Redis. Tasks to start, stop, reset and
>    migrate.
> 3. **Framework.** Copy `jupiter.framework` with its tests. Keep the framework name check.
> 4. **Server.** A `forge.core` package and a web API with one readonly use case (health).
> 5. **Client generation.** A TypeScript client generated from the server's OpenAPI, as
>    `generate-client-code` does in Thrive.
> 6. **Web UI and landing.** One page each. The web UI calls the health use case.
> 7. **Test harness.** Unit tests with a `World` on real Postgres, TypeScript tests, and one
>    browser test through web UI, server and database.
> 8. **CI.** GitHub Actions running check, test and the browser test.
>
> **Done when:** on a clean machine, install and one run command show both sites working, and CI
> is green.

The plan also chose: one repository set up like Thrive (mise, uv, pnpm), the framework keeping
the name `jupiter.framework`, product code in `forge.core`, Postgres only, one server process
with modules, the agent worker as a separate program, and React Router for both sites.

Asked about how much of the framework to copy, the owner agreed to remove only SQLite.

Asked again after the approval, about how to run it:

> Can we use the same patterns as in Thrive. We won't need universes, just environments and
> instances basically, but we should be able to do mise run:srv --instance foo and run these
> things (including the services)

And on approving that:

> Yes, we should have an octopon prefix here for all these so pm2 doesn't get confused. Ditto,
> the Config.global and the structure of config and secrets files is something to replicate

And after seeing the framework, which has none of it:

> Can you leave on the concept of universe ... it may yet prove useful for this app

And on seeing the server, whose packages were named after ThoughtForge:

> We should not use the "forge" name here ... I think octopon is enough as a codename
