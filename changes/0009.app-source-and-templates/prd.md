# The source of an app, and templates

An app in ThoughtForge is a name and a description so far. With this it has source: files with a
history, made from a template. Everybody in the organisation can look through both. Nobody can change
the files yet. That is what the agent does, in the next step.

The five templates come from the Anvil, where they work: each passes its own checks and builds.

## What changes in `spec`

### Template, a new concept

A template is what an app of one kind starts from. It has the files for the agent to build on, and its
description says when to use it. An app gets a copy, so a later version of the template does not change
it. Templates come with ThoughtForge, and users do not add their own.

| Template | For |
| --- | --- |
| Single page app | People who come to do something, in the browser |
| Presentation site | Visitors who read about a product, company or event |
| Docs site | Documentation, guides and handbooks, written in Markdown |
| Command line program | Scripts and tools used from a terminal, in Python |
| Empty | When no other one fits. It chooses no technology |

### App, changed

- An app has source, which are its files and their history.
- It knows which template it was made from, and which version of it.

### Apps, changed

- Who creates an app picks a template. None is picked for them, and each says what it is for and what is
  in it.
- Creating it takes a moment. If something goes wrong halfway, the app is there and says that it is not
  ready. Anybody can try again, and ThoughtForge also does so by itself.
- Changing the name of an app later changes nothing in its files.
- Deleting an app also deletes its source.
- Apps from before this get the source of the template Empty.

### App source, a new feature

- Every member can look through the folders and files of an app, as they are now, also of an archived one.
- A file shows as text with the numbers of its lines. One that is no text, or is too long, says so.
- The history has every change, with the newest first: who made it, when, and why. Opening one shows
  which files it changed, and what was added and removed.
- Somebody who is not in the organisation cannot tell that any of this exists, as with the app.

## What changes in `stack`

| What | How it changes |
| --- | --- |
| `templates` | New, in `templates`: a folder for each, with a `template.yaml` and the files |
| `core` | The source of apps, kept in git, and the use cases for templates, files and history |
| `webapi` | Has a folder on disk for the repositories, and needs `git` |
| `webapi-finish-apps` | A new job, every hour, which finishes apps that were not made completely |
| `webapi-gc` | Also deletes the repositories of apps that are gone |
| git, external | Keeps the source of apps |

- The folder is `APP_SOURCES_PATH`. In an instance it is next to the data of Postgres, and
  `mise run run:db:clear` deletes both.
- `mise run test:templates` makes an app from each template, and runs its own install, check, test and
  build. In CI that only runs when something in `templates` or in what fills them in changed, as it
  downloads packages.

## What changes in `design`

See [the design](design.md).

## What changes in `legal`

**This is for the owner to decide.** The repository is under the Elastic License 2.0, and that would
then also hold for what every app starts with. Its owner could not do with it what they want. So the
files that an app gets are to be under MIT No Attribution (MIT-0), with a `LICENSE` in `templates`. It
lets anybody do anything with them, and asks for nothing. The rest of the repository stays as it is.

## What the templates need

They are written for the Anvil, so copying them is not enough:

- **The name.** In the Anvil it is also that of a folder, so it is like `my-tool`. In ThoughtForge it can
  be anything, and `Ada's "Big" App` would break `package.json`. So there is the name as people see it,
  and a plain one made from it for where only that will do.
- **Fixed versions.** They take the latest versions of their packages, so a new app could be broken
  without anybody changing anything. They get fixed versions of the tools, and lock files.
- **How a change goes.** They know of `changes`, but not of a status for each element or of updating the
  spec at approval. They get what ThoughtForge does itself.
- **What is about the Anvil**, such as settings for being in a folder below it, goes.

## Where this differs from the build plan

- **Stuck apps are finished, and not cleaned up.** Making the source again is safe, and deleting an app
  that somebody asked for is not what they want.
- **Branches and merging come in step D**, where they are used for the first time.

## Tasks

Each is a pull request.

1. **Git on disk:** what keeps the source of apps, with its folder in an instance.
2. **Templates, the first two:** reading and filling them in, Empty and Command line program, and
   `test:templates`.
3. **Templates, the other three:** Docs site, Presentation site and Single page app.
4. **Creating an app from one:** picking it, making the source, trying again, the new job, and deleting.
5. **Files:** looking through them.
6. **History:** the changes, and what is in each.

## Done when

- An app made from each template passes its own checks, also with a name like `Ada's "Big" App 🚀`.
- The server can stop at any moment while it makes an app, and the app is ready later, once.
- A member looks through the files and the history in the browser, and somebody else gets what they get
  for an app that is not there.

## Decisions

- [The source of an app is a git repository on the disk of the server](adrs/git-on-disk.md).
- [An app is saved first, and ready once it has its source](adrs/saved-first-ready-later.md).
- [A template is a plain copy with a few names filled in](adrs/templates-are-plain-copies.md).
- [What an app gets from a template is free of conditions](adrs/what-an-app-gets-is-free.md).

## Not in here

- Changing files, by hand or with an agent
- Downloading the source, or cloning it with git
- Colors for code, and showing Markdown as it would look
- A template with a server and a database, and having ThoughtForge suggest one
- Telling which apps are behind their template
