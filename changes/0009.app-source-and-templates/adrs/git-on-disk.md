# ADR: The source of an app is a git repository on the disk of the server

## Status

Accepted (2027-01-01).

## Context

An app needs its files and every change to them. Agents work on branches of it, and people have to get
their source out again one day. All of that is what git does.

A server for git, such as Forgejo, would bring its own users, pages and database. A library, such as
libgit2, cannot do all that we need later, such as handing work over as a bundle.

## Decision

- Each app has a bare repository in a folder of the server. Nothing is ever checked out there.
- We run the `git` program for it. It is behind a port, `AppSource`, so that a server for git can take
  its place.
- A repository has a random name, which the app knows. So if the database is cleared or restored, an app
  never gets the files of another one with the same number.
- `git` runs without the settings of whoever runs the server, and without hooks.
- What comes from a user, such as the path of a file, is never read as an option of `git`.
- The first change in the history is by ThoughtForge, and has no email address of a user in it.

## Consequences

- The database and the folder have to be backed up together. They can disagree, which is for
  [the order in which an app is made](saved-first-ready-later.md) to handle.
- All servers have to reach the same disk. There is one server process, so that is so for now.
- Whoever runs ThoughtForge needs `git`. Developers have it.
