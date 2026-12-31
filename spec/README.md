# Spec

ThoughtForge is one tool to build, iterate on and operate software with AI agents, from a living
spec that a person or a team owns. It is for people who are not experts too.

Nothing of it is built yet. Each [change](../changes/README.md) adds its part here once it is
approved.

## Users

- **A member of an organisation** works on its apps (planned, 0003)
- **An owner of an organisation** also decides who is in it (planned, 0003)
- **An admin of the instance** looks after the accounts (planned, 0003)

## Concepts

What users have to understand. Each has a file, which says how far it is.

- [User](concepts/user.md)
- [Organisation](concepts/organisation.md)
- [Member](concepts/member.md)
- [Invite](concepts/invite.md)
- [App](concepts/app.md)

## Features

What users can do. Each has a file too.

- [Signing up and in](features/sign-up-and-sign-in.md)
- [Organisations and members](features/organisations-and-members.md)
- [Apps](features/apps.md)
- [Account](features/account.md)
- [Administration](features/administration.md)
- [Clearing abandoned sign-ups](features/clearing-abandoned-sign-ups.md)

## Rules

What must always be true.

- An organisation always has an owner. The last one cannot leave, be removed or become a member,
  also when two people try at the same moment (planned, 0003)
- Someone who is not in an organisation cannot tell that it, or anything in it, exists
  (planned, 0003)
- An address cannot be invited if it is a member already, has a pending invite to the same
  organisation, or belongs to a closed account (planned, 0003)
- An invite can only be used by an account with its email address, and a verified one where
  addresses are verified (planned, 0003)
- Losing a role or a membership takes effect with the next request (planned, 0003)
- An account cannot be closed while it is the last owner of an organisation with other members.
  If an admin removes such a user, the member who joined first becomes the owner (planned, 0003)
- An admin cannot be removed, or close their account (planned, 0003)
- The address of a closed account cannot sign up again (planned, 0003)

## What it does not do

- An admin does not see the organisations or apps of others (planned, 0003)
