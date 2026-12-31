# Users and apps

People get accounts, form organisations, and keep a list of apps in them. An app is only a name
and a description until the next step gives it source code.

## What changes in `spec`

### Users

- **A member of an organisation**, who works on its apps.
- **An owner of an organisation**, who also decides who is in it.
- **An admin of the instance**, who looks after the accounts.

### Concepts

| Concept | What it is |
| --- | --- |
| User | A person with an account: an email address, a name and a timezone |
| Organisation | Those who work on the same apps. It has a name |
| Member | A user in an organisation, as `owner` or `member`. A user can be in several, or in none |
| Invite | An offer to join an organisation, for one email address |
| App | What people build. It belongs to one organisation, and has a name and a description |

### Features

#### Signing up and in

- Anybody can sign up with an email address, a name and a password. They then see a recovery
  token, once, and are asked to keep it.
- With email verification on, a code goes to the address. Until it is entered, the account can
  do nothing else. It is off on a developer's machine.
- A forgotten password is replaced using the recovery token, which gives a new token. This is how
  Thrive does it, and needs no email.
- Somebody new has no organisation. They create one, or open an invite they got.

#### Organisations and members

- Any user can create organisations, and is the owner of those they create.
- Owners invite people, revoke invites, change roles and remove members. Members see who else is
  there.
- Anybody but the last owner can leave.
- Invites work as on a self-hosted Thrive, for an organisation instead of an instance. An owner
  makes one for an email address, with a role and an optional note, and gets a link to send in
  their own way. It is good for 30 days and one use.
- Owners see all the invites of the organisation, whoever made them, the newest first. The list
  has the used, expired and revoked ones too, each with its status. A pending one has its link to
  copy, and can be revoked.
- Somebody new signs up on the page of the invite, and is then in the organisation. Somebody with
  an account signs in and accepts.

#### Apps

- Every member can create, change, archive and restore the organisation's apps.
- Only an owner can delete one, for good, and only once it is archived.

#### Account

- Name and timezone, light or dark, and the width of the menu.
- Closing the account. Organisations where nobody else is go with it.

#### Administration

- Admins find and look at users, remove them, and make them admins.
- The first user of an instance is its admin.

#### Clearing abandoned sign-ups

- Accounts whose address was not verified within 7 days are deleted, every day.

### Rules

- An organisation always has an owner. The last one cannot leave, be removed or become a member,
  also when two people try at the same moment.
- Someone who is not in an organisation cannot tell that it, or anything in it, exists.
- An address cannot be invited if it is a member already, has a pending invite to the same
  organisation, or belongs to a closed account.
- An invite can only be used by an account with its email address, and a verified one where
  verification is on.
- Losing a role or a membership takes effect with the next request.
- An account cannot be closed while it is the last owner of an organisation with other members.
  If an admin removes such a user, the member who joined first becomes the owner.
- An admin cannot be removed, or close their account.
- The address of a closed account cannot sign up again.

### What it does not do

An admin does not see the organisations or apps of others.

## What changes in `stack`

| Component | What changes |
| --- | --- |
| `core` | Gets the modules `users`, with accounts and organisations, and `apps` |
| `webapi-clear-abandoned-users` | New, in `src/webapi/clear-abandoned-users-do-all`: a program that clears abandoned sign-ups and stops. pm2 starts it once a day. As in Thrive, each such job is a program |
| `webui` | Gets MUI and the rest of the design system |
| Resend, external | New: sends the verification emails, where that is on |

The framework stays as it is.

## What changes in `design`

There is nothing yet, and it gets Thrive's design system. [The design](design.md) says how.

## What changes in `legal`

Nothing. ThoughtForge will hold names and email addresses, so terms and a privacy policy are
needed before anybody outside signs up. [The plan](../plan.md) has that now.

## Tasks, with a pull request for each

1. **Look.** The theme, colors, fonts, forms and errors of Strata. The page that is there now
   uses it, in light and dark.
2. **Sign-up and sign-in.** Users with a password, the recovery token, signing in and out, and
   resetting a password, each with its page. `World` gets users.
3. **Email verification.** The code, its page, and sending it through Resend. On a developer's
   machine, the code is printed in the log instead.
4. **Layout.** The columns, menu, header, footer and keys of Strata, around an empty page for
   somebody without an organisation.
5. **Organisations.** Creating one, listing your own and switching between them. The use case
   bases that check membership, and the test described below.
6. **Members.** Everything about members and invites.
7. **Apps.** All of it. The browser test for "done when" comes here.
8. **Account.** Profile, appearance and closing it.
9. **Administration.** The first user as admin, and the pages for admins.
10. **Abandoned sign-ups.** The program that clears them.

**Access tests.** A table says for each use case who may use it: anybody, a user, a member, an
owner or an admin. One test goes through all the use cases there are and tries each as every one
of those, and as an owner of another organisation. It fails for a use case that is not in the
table.

## Done when

In a browser, somebody signs up and creates an organisation and an app. A second person accepts
an invite and sees the app. A third, with an organisation of their own, does not, also when they
open its address. Every use case is in the access table.

## Decisions

- [Users and organisations are many to many](adrs/users-and-organisations.md).
- [Each request says which organisation it is for](adrs/organisation-in-each-request.md).
- [Invites work as on a self-hosted Thrive](adrs/invites-as-in-thrive.md).
- [An admin of the instance is not an owner](adrs/instance-admins.md).
- [The design system is copied from Thrive](adrs/design-system-from-thrive.md).

## Not in here

- Google and Apple, linking ways to sign in, changing a password while signed in, renaming or
  closing an organisation, pictures of users, devices, notifications, and the API and MCP servers
  with their keys. They are in [the plan](../plan.md).
- Source code and templates for an app. That is the next step.
- Limits on how often somebody can try a password. Needed before this runs anywhere public, and
  in the plan too.
