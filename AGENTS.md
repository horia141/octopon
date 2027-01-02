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
| [`templates`](templates/README.md) | What an app that somebody makes starts with. Its license is another one |
| `src` | The code, with a folder for each package |
| `gen` | The code that is generated: the TypeScript client of the web API. Never edit it |
| [`itests`](itests/README.md) | The browser tests, which use ThoughtForge as a person would |
| `mise.toml` and `tasks` | The tools, and the everyday tasks |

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

- **People see ThoughtForge, and the code says octopon**, as in `octopon.core` and `OctoponPorts`. The
  framework has neither name.
- **One definition per file.** A use case is in a file of its own with its args and result, and
  so is each entity, value and enum. The file is named after it.
- **Few files with just one function.** Put a function in the file of what it is about, or of what
  uses it. How the core configures the framework is all in `octopon/core/config.py`: its ports and
  properties, and the bases of its use cases. How a program does is all in its own `config.py`.
- **Each source file has a test file next to it**, `foo.test.py` for `foo.py` and `foo.test.ts`
  for `foo.ts`, which tests only that file. One that only has types needs none.
- **Every line and branch of the Python code is tested**, and nearly every line of the TypeScript
  code. Delete what no test can reach, instead of leaving it out of the coverage. The one
  exception is a file that only puts a program together and starts it. It says so near its top,
  as in `# Wiring: builds the server from its config, and serves it.`
- What only tests use goes in a package named `testing`. Nothing else imports that.
- **A use case is tested in a `World`**, with a real database: take the `world` fixture and
  `await world.execute(SomeUseCase, SomeArgs(...))`, which runs it as Ada, who has signed up. Replace
  only what is outside of ThoughtForge.
  `make_world` opens one that differs in something. Both are in `octopon/core/testing`.
- **A browser test is for what only a browser can show**, such as that something works all the way
  through. The rest is a unit test.

## Checking your work

| Task | What it does |
| --- | --- |
| `mise run install` | Installs dependencies, and compiles the client |
| `mise run check` | Runs the linters, type checkers and convention checks |
| `mise run lint:fix` | Fixes what can be fixed automatically |
| `mise run test` | Runs the unit tests, with coverage. `--lang python` or `--lang ts` runs one side |
| `mise run test:int` | Runs the browser tests, on an instance that it makes and deletes again. `--instance <name>` tests one that is up |
| `mise run test:worker` | Builds the container that agents work in, and has the agent that pretends work in it. It takes some minutes the first time |
| `mise run test:templates` | Makes an app from each template, and runs its install, check, test and builds. It downloads their packages |

- `check` and `test` have to pass before a task is done, and so does `test:int` after a change to a
  site, the server or how they are started. `test:templates` has to pass after a change to one, and `test:worker` after
  one to the worker or its container. CI runs the first three on every pull request and on `main`, and those two if they could
  have broken, only on Linux. `.github/actions/setup` has what its jobs start with.
- A check that is about the repository as a whole, and not one source file, goes in
  `tasks/_resources/check/conventions`. Those there now hold the changes to their statuses and
  checksums, and the elements of the spec, design and stack to the changes they name.
- After a change to what the server takes or gives, run `mise run generate-client-code` and commit
  what it makes. `check` fails if that was forgotten. Compiling is all that `mise run prepare` does.
- A package imports only those below it: the framework, then the core, then the programs. One module
  of the core reaches another only through what is in its `public` package.
- Each package has its tasks in a `package.mise.toml`, such as `mise run package:src:core:lint`,
  `:fix` and `:test`. `check`, `lint:fix` and `test` run those of all, and `root.mise.toml` has the
  rest. A new package copies the file of another, and is listed in `mise.toml`, and in
  `pyproject.toml` or `pnpm-workspace.yaml`.
- The core has TypeScript next to its Python, which the sites share. They import it as
  `@octopon/core/…`, and it imports itself as `#/core/…`.
- A tool in `mise.toml` has a fixed version.

## Running it

An instance is a running copy with data of its own. Here it is always in the universe `dev` and
the environment `local`. [This ADR](changes/0002.scaffold/adrs/environments-and-instances.md) says
what those are. Running one needs Docker, and so do the browser tests. `check` and `test` do not.

| Task | What it does |
| --- | --- |
| `mise run run:srv` | Runs an instance until you quit. `--clear-first` deletes its data first. `--email-verification-strategy verify` asks new users for a code, which is in `webapi.log`. `--auth-provider local-google-apple` lets them sign in with Google and Apple too, which needs keys, and for Apple a tunnel: see [the README of the server](src/webapi/srv/README.md). `--notifications push` lets them be sent notifications on their devices, which needs a key for each kind of device: the same README has them. `--agent claude` has Claude change apps, which needs a key: see [the README of what looks after runs](src/webapi/runs/README.md). `--agent-host docker` has agents work in containers, as Claude always does: see [the README of the worker](src/agent-worker/README.md#where-it-runs) |
| `mise run run:stop` | Stops one from elsewhere |
| `mise run run:web` | Opens the web UI of one that runs in the browser |
| `mise run run:desktop` | Opens the desktop app on one that runs |
| `mise run run:mobile --platform ios` | Opens the mobile app on one that runs, in a simulator, or with `android` in an emulator. It takes Xcode and CocoaPods, or Android Studio. On an iPhone, Google and Apple also take a tunnel: see [its README](src/mobile/README.md#google-and-apple) |
| `mise run run:dev:logs <service>` | Follows what one of its processes says |
| `mise run run:db:migrate` | Only migrates its database, which the server does too when it starts |
| `mise run run:db:clear` | Deletes its data. It asks first |
| `mise run run:instance:list` | Lists the instances, and the addresses of those that run |
| `mise run run:instance:remove <instance>` | Deletes one. It asks first |

- They take `--instance <name>`, and use `dev` without it. **Use one of your own for your work**,
  such as one named after the branch. Somebody may have work in `dev`, so don't clear it unless
  you are asked to.
- All that an instance has is in `.build-cache/run/<instance>`: data, `<service>.log`, and
  `<service>.url` with the address.
- A new process goes in `tasks/_resources/run/pm2.config.cjs`. Its name starts with
  `octopon:<instance>:`, as pm2 has one list for the whole machine.

## Config and secrets

| File | In git | What it has |
| --- | --- | --- |
| `src/Config.global` | Yes | What is the same for every program |
| `Config.project` in a package | Yes | What only that program needs, with `FAKEFAKE` for a key |
| `Config.project.secret` next to it | No | The real keys of that program |
| `secrets/Config.secrets` | No | The keys that tasks need |

A variable that is set already wins over the two that are in git. The repository is public, so a
real key never goes in those.
