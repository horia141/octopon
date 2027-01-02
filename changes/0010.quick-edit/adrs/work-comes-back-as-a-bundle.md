# ADR: Work comes back as a git bundle, and is accepted as one change

## Status

Accepted (2027-01-02). It builds on [0009/git-on-disk](../../0009.app-source-and-templates/adrs/git-on-disk.md).

## Context

The agent needs the files of the app, and git for its own work. A repository can have settings and hooks that
run programs. So the server may not run git in a folder that an agent can write to, and the agent may not
write to ours.

Git can put commits in one file, a bundle, which another repository takes them from.

## Decision

- A worker gets the app as a bundle, and makes a repository of its own from it.
- Each time the agent ends, because it is done, was stopped or reached the limit, the worker commits and
  sends a bundle with what is new.
  That is also how the work of a worker that went silent is there for the next one.
- The program that looks after runs checks the bundle and takes only the one branch of that quick edit
  from it, with git checking each object. Nothing else that is in a bundle gets in.
- Work is on a branch of its own in the repository of the app, which Files and History do not show.
- Accepting makes one new commit with all of it, and then deletes the branch. The server makes it, so
  who it is by is what we say, and not what an agent wrote. It is by the member who started the quick edit,
  with no email address.
- Only accepting changes the main branch, and an app has one open quick edit. So there is never anything to
  merge. If the main branch moved all the same, accepting is refused.
- Accepting is saved as started before it is done in git, as with
  [making an app](../../0009.app-source-and-templates/adrs/saved-first-ready-later.md). If it stops in
  between, it is finished later, once.

## Consequences

- The history has one change for each quick edit, which says why. The steps in between are in the
  conversation.
- What an agent did since the last bundle is lost when its worker dies. It does that part again,
  which costs again.
- An app that nobody decides on cannot get another quick edit. Any member can discard the open one.
- A bundle can be too large, such as when somebody has the agent add videos. Then the quick edit fails
  and says so.
