# The core

ThoughtForge itself: its use cases, entities and what they are kept in. It is built on the
[framework](../alib/py/framework/README.md), and the programs run what is here.

- `octopon/core` has the code, in a package for each area, such as `health`. In there, `use_case` has
  what the area can do, and `impl` what depends on a particular technology.
- An area such as `users` or `apps` may be a service of its own one day. So it uses only what another
  one has in its `public` package.
- `octopon/core/config.py` has how all of it configures the framework, such as what every use case can
  reach, and what is known of the instance.
- The TypeScript next to the Python is what the sites share, such as how they read their config and
  call the web API.
- `octopon/core/infra/component` has Strata, which the [design](../../design/README.md) describes.
  Its colors and sizes are in `strata-tokens.ts`, and `strata-theme.ts` makes the theme of
  [MUI](https://mui.com) from them. A component gets its colors from there, and has none of its own.
- `octopon/core/apps/sub/source` has the source of apps. Everything gets to it through `AppSource`, which
  says nothing of git or of folders on a disk. Its tests use real repositories, in a folder of their own.
- `octopon/core/apps/sub/template` reads the [templates](../../templates/README.md) and fills in the name of an
  app.
- An app is saved before its source is made, as `octopon/core/apps/service/finish.py` does. So whatever
  goes wrong can be tried again, by somebody or by the job that finishes apps. The source of an app
  that is deleted goes after it, and what stays behind is deleted once a day.
- `octopon/core/builder/sub/quick_edit` has the quick edits, each of which is a run of `StartQuickEditUseCase`.
  The files are on a branch in the source of the app. Every time that the agent is done they come back
  as a git bundle, which is checked before anything of it gets there. Accepting one takes two steps, as
  making the source of an app does, so that whatever goes wrong is finished later.
- `octopon/core/testing` has what the tests are built on. A test of a use case runs it in a `World`,
  which has a real database of its own, a user and a clock that stands still. A test of a component
  shows it with `renderWithProviders`, and one of a page with `renderRoute`. Its loader and action
  get the fake API client of `fake-api-client.ts`.
- A use case that is about an organisation is built on one of the `Organisation…` bases of `config.py`,
  which look up what the user may do there. It loads what is in the organisation with
  `_load_in_organisation`, which does not find what is in another one. One that has to look at all
  the members or invites before it changes them locks the organisation first. Every use case is in the
  table of
  `octopon/core/testing/access.py`, which says who may use it, and a test tries each as everybody.
- `migrations` has the changes to the database, in the order that they are applied. The server
  applies them when it starts. A new one is a file in `migrations/versions`, named after its date
  and time, that has the `revision` of the one before it as its `down_revision`.
