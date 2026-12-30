# ThoughtForge

A tool to build, iterate on and operate software with AI agents, from a living spec. It is
built the way projects built with it are to be, starting with how it is described.

## Where things are

| Place | What it says |
| --- | --- |
| [`spec`](spec/README.md) | What the product does and for whom, with a file for each feature in `spec/features` and each concept in `spec/concepts` |
| [`stack`](stack/README.md) | The components, how they are connected, and what they are made with |
| [`design`](design/README.md) | What everything that people see has in common |
| [`legal`](legal/README.md) | The license, privacy policy and the like |
| [`changes`](changes/README.md) | Each piece of work: what was asked, what was approved, and the decisions made, as ADRs in `changes/*/adrs` |
| `src` | The code, with a folder for each package. Nothing there yet |
| `mise.toml` and `tasks` | The tools, and the everyday tasks |
| `compose.yaml` | Postgres and Redis, for running ThoughtForge on your own machine |

## Working on a change

Every piece of work is a change, with a folder in `changes`. [Its README](changes/README.md)
has the steps. The ones that matter most:

- **Nothing is built before it is approved.** Write the documents, and ask.
- **The spec is updated at approval**, before there is any code, and says what is planned.
- **A change is done when spec, stack, design, legal and code agree.**
- If a document has to change after its approval, ask again.

## Keeping them together

- `spec`, `stack`, `design` and `legal` say what should be true, and the code what is true.
  The status of each element says whether the two are meant to agree yet. If something is
  `built` and they disagree, one of them has a bug: find out which before changing either.
- They only have what should survive a rewrite of the code. What can be read from the code
  stays there.
- A concept is something that users have to understand. Not every entity in the code is one.
- Why something is the way it is goes in an ADR, and not in the other folders. Read the ADRs
  for the area you work on. Don't contradict one: write a new one that replaces it, and say so
  in the status of the old one.
- `legal` is up to the owner. Change it only if the approved change says so.

## Writing code

- **One definition per file.** A use case is in a file of its own with its args and result, and
  so is each entity, value and enum. The file is named after it.
- **Each source file has a test file next to it**, `foo.test.py` for `foo.py` and `foo.test.ts`
  for `foo.ts`, which tests only that file.
- **Every line and branch of the Python code is tested**, and nearly every line of the TypeScript
  code. Delete what no test can reach, instead of leaving it out of the coverage. The one
  exception is a file that only puts a program together and starts it. It says so near its top,
  as in `# Wiring: builds the server from its config, and serves it.`
- What only tests use goes in a package named `testing`. Nothing else imports that.

## Checking your work

| Task | What it does |
| --- | --- |
| `mise run install` | Installs dependencies |
| `mise run check` | Runs the linters, type checkers and convention checks |
| `mise run lint:fix` | Fixes what can be fixed automatically |
| `mise run test` | Runs the unit tests, with coverage. `--lang python` or `--lang ts` runs one side |

- `check` and `test` have to pass before a task is done. CI runs both on every pull request.
- A check that is about the repository as a whole, and not one source file, goes in
  `tasks/_resources/check/conventions`. Those there now hold the changes to their statuses and
  checksums, and the elements of the spec, design and stack to the changes they name.
- A new package needs no tasks of its own. List it in `pyproject.toml` or `pnpm-workspace.yaml`,
  and the tasks find it.
- A tool in `mise.toml` has a fixed version.

## Local services

These need Docker. Checks and tests do not.

| Task | What it does |
| --- | --- |
| `mise run services:start` | Starts Postgres and Redis, and waits until they are ready |
| `mise run services:stop` | Stops them, and keeps their data |
| `mise run services:reset` | Deletes their data, and starts them empty. It asks first |
| `mise run db:migrate` | Starts them, and brings the database up to date. There are no migrations yet |

Somebody may have work in the local database, so don't reset it unless you are asked to.
