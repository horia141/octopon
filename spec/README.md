# Spec

ThoughtForge is one tool to build, iterate on and operate software with AI agents, from a living
spec that a person or a team owns. It is for people who are not experts too.

Little of it is built yet. Each [change](../changes/README.md) adds its part here once it is
approved.

## Users

- **A member of an organisation** works on its apps
- **An owner of an organisation** also decides who is in it

## Concepts

What users have to understand. Each has a file, which says how far it is.

- [User](concepts/user.md)
- [Organisation](concepts/organisation.md)
- [Member](concepts/member.md)
- [Invite](concepts/invite.md)
- [App](concepts/app.md)
- [Template](concepts/template.md)
- [Quick edit](concepts/quick-edit.md)
- [Device](concepts/device.md)

## Features

What users can do. Each has a file too.

- [Signing up and in](features/sign-up-and-sign-in.md)
- [Organisations and members](features/organisations-and-members.md)
- [Apps](features/apps.md)
- [App source](features/app-source.md)
- [Quick edits](features/quick-edits.md)
- [Account](features/account.md)
- [Devices](features/devices.md)
- [Notifications](features/notifications.md)
- [Desktop and mobile](features/desktop-and-mobile.md)
- [Clearing abandoned sign-ups](features/clearing-abandoned-sign-ups.md)
- [Keeping up with Google and Apple](features/keeping-up-with-google-and-apple.md)

## Rules

What must always be true.

- An organisation always has an owner. The last one cannot leave, be removed or become a member,
  also when two people try at the same moment
- Someone who is not in an organisation cannot tell that it, or anything in it, exists
- An app is never deleted because making it failed
- An app changes only when a member accepts a quick edit (planned, 0010)
- An app never has more than one open quick edit, also when two people start one at the same moment
  (planned, 0010)
- Nothing that an agent finished is lost because something of ours stopped (planned, 0010)
- An agent can reach only the app that it works on, and nothing else that is in ThoughtForge (planned, 0010)
- Whoever follows a run sees all of it, once and in order, however often they lose the connection
  (planned, 0010)
- An address cannot be invited if it is a member already, or has a pending invite to the same
  organisation
- An invite can only be used by an account with its email address, and a verified one where
  addresses are verified
- Losing a role or a membership takes effect with the next request
- An account cannot be closed while it is the last owner of an organisation with other members
- The address of a closed account cannot sign up again, or be invited
- An account at Google or Apple belongs to one user, and stays with a closed account as the address
  does
- Having the same address is never enough to get into an account
- Everybody has at least one way to sign in
- A notification reaches a device only for the user who is signed in there
- A notification can get lost, so nothing may depend on one

## What it does not do

- No user looks after the accounts of all the others
