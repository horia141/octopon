# Scaffold

Everything that ThoughtForge needs to be developed, run and tested, with almost nothing in it.
Later changes then add product, and not plumbing.

## What changes in `spec`

Nothing. Health and the two placeholder pages are not something users come for.

## What changes in `stack`

These components, all `planned` until their pull request:

| Component | Path | What it is |
| --- | --- | --- |
| `framework` | `src/alib/py/framework` | `jupiter.framework`, from Thrive. Knows nothing of ThoughtForge |
| `core` | `src/core` | `octopon.core`: the use cases, entities and migrations |
| `webapi` | `src/webapi/srv` | `octopon.webapi`: the one server process, which serves the use cases of `core` |
| `webapi-client` | `gen/ts/webapi-client` | The TypeScript client, generated |
| `webui` | `src/webui` | The web app, with React Router |
| `landing` | `src/landing` | The public site, with React Router, built into static files |
| `itests` | `itests` | The browser tests |

And as external: Postgres, and Redis. Nothing uses Redis before step D.

## Tasks, with a pull request for each

1. **Tooling.** mise, uv and pnpm, with fixed versions. The tasks `install`, `check`, `lint:fix`
   and `test`. Python code is held to full coverage and TypeScript to a floor, as in Thrive.
   Convention checks, among them that changes, statuses and checksums are right.
2. **Instances.** `mise run run:srv --instance foo` runs everything there is in an instance of
   its own, which is Postgres and Redis for now. `run:stop` stops it, `run:db:clear` deletes its
   data, `run:instance:list` and `run:instance:remove` are for all of them, and `run:dev:logs`
   shows what a process says. What deletes data asks first. The config and secrets files are
   those of Thrive, starting with `src/Config.global` and `secrets/Config.secrets`.
3. **Framework.** The copy without SQLite, with its tests. The name check keeps Thrive's words
   and gets ThoughtForge's.
4. **Server.** Health is a guest readonly use case that reads from the database, and says
   whether that worked. The framework's own `/healthz` stays, and only says that the process is
   up. The server joins `run:srv`, and migrates the database when it starts. `run:db:migrate`
   does only that. The universe, environment and instance are in `octopon.core`, and so is what
   reads the config files. `UNIVERSE` joins the other two in `src/Config.global`.
5. **Client generation.** `mise run generate-client-code`. A check fails if the client in git is
   not what the server gives.
6. **Web UI and landing.** A page each. The one of the web UI shows the result of health. Both
   join `run:srv`, and `run:web` opens the web UI in the browser.
7. **Test harness.** The `World` for `octopon.core`, tests for TypeScript, and one browser test
   that sees health go through to the database.
8. **CI.** Check, test and the browser test, on pull requests and on `main`.

**One difference from the plan:** the part of CI that runs check and test comes with task 1, so
that every pull request after it is checked. Task 8 adds the browser test and the clean install.

## Done when

On a clean machine with Docker and mise, `mise run install` and `mise run run:srv` show both
sites working, and CI is green. A second instance can run next to the first.

## Decisions

- [One repository, set up like Thrive](adrs/one-repository-set-up-like-thrive.md).
- [The framework is copied from Thrive, without SQLite](adrs/framework-copied-from-thrive.md).
- [Postgres only, and tests start their own](adrs/postgres-only.md).
- [Universes, environments and instances, as in Thrive](adrs/environments-and-instances.md).
- [Config and secrets files, as in Thrive](adrs/config-and-secrets-files.md).
- [One server process, with modules](adrs/one-server-with-modules.md).

## Not in here

- Any look. The pages are plain, so there is no `design.md`. Whether to take over Thrive's design
  system is to be decided before step B, which has the first real screens.
- Users, apps and everything else of the product.
- A Python client, an API, an MCP server and a command line. Nothing needs them yet.
- Deploying anything.
