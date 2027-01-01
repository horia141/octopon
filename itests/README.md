# The browser tests

They use ThoughtForge as a person would, through a browser and everything behind it. They are in
Python, with [Playwright](https://playwright.dev/python/), and import nothing of ours.

```bash
mise run test:int
```

This starts an instance for them, and deletes it when they are done. The first time it also
downloads a browser. After a failure, what the pages looked like and what the processes said are in
`.build-cache/test/itests/<instance>`.

While you write a test, it is quicker to keep an instance up and test that one:

```bash
mise run run:srv --instance mine
mise run test:int --instance mine --headed --filter sign_in
```

The instance that is made for them verifies email addresses, and has Google and Apple with keys that are
not real, and notifications. One of yours does so only if you start it with
`--email-verification-strategy verify`, `--auth-provider local-google-apple` and
`--notifications push`, and the tests of that are skipped without it.

- There is a folder for each part of ThoughtForge that people open, such as `webui`, and in it a file
  for each thing they do there.
- `page.goto("/")` opens the web UI of the instance: `conftest.py` says where that is.
- The first user of an instance is its admin. `conftest.py` signs one up before the first test, as
  `admin@example.com`. On an instance where somebody else was first, the tests of that are skipped.
- `helpers.py` has the steps that several tests take, such as signing up.
- A test looks for what a person would, such as a heading or a button by its name, and never for a
  class or an id.
