# Signing in with Google and Apple

People can use the account they have at Google or Apple, instead of a password or next to one. It
works as in Thrive. An instance only has it if it is set up for it.

## What changes in `spec`

### Signing up and in

- Where an instance has Google and Apple, the pages for signing up, signing in and an invite have a
  button for each.
- The first time, it creates an account. After that it signs in to that account, also when the
  person has changed their address at Google or Apple.
- There is no password then, and no recovery token. The page for a forgotten password says so.
- The name and address come from Google or Apple. Apple gives the name only the first time. If
  there is none, the name is the start of the address.
- An address that Google or Apple has verified needs no code from us.
- If an account has the address already, nothing is created or connected. The person is told how
  that account signs in, and that they can connect the other one on the account page.
- An invite works too: whoever signs up from its page is then in the organisation. The address has
  to be that of the invite, as always.
- Whoever changes their mind at Google or Apple is back on the page to sign in.

### Account

- The page has the ways to sign in: email and password, Google and Apple. It says how the account
  was created.
- Google and Apple can be connected. A password can be added, once the address is verified, which
  shows a recovery token.
- Each can be taken off again, except for the last one.
- A password can be changed, which takes the current one.
- Closing the account also revokes what we have from Apple, as Apple requires. If that fails, the
  account is closed all the same.

### Keeping up with Google and Apple

- Every day, the name and address of those who signed up with Google become what they are at
  Google. So a name that they change on the account page changes back.
- For others nothing changes, also if they connected Google later. Apple does not say what
  changed.
- If somebody took our access away at Google or Apple, we no longer ask there. They can still sign
  in, which gives it again.

### Administration

- The page of a user also says how they signed up, and how they can sign in.

### Clearing abandoned sign-ups

- The daily program also tries again to revoke what we have from Apple, for accounts closed in the
  last 30 days where that failed.

### Rules

- An account at Google or Apple belongs to one user, and stays with a closed account as the address
  does.
- Having the same address is never enough to get into an account.
- Everybody has at least one way to sign in.

## What changes in `stack`

| Component | What changes |
| --- | --- |
| `core` | The parts of `users` that talk to Google and Apple |
| `webapi-sync-google-user-data` | New, in `src/webapi/sync-google-user-data-do-all`: the daily program for Google |
| `webapi-sync-apple-user-data` | New, in `src/webapi/sync-apple-user-data-do-all`: the daily program for Apple |
| `webapi-clear-abandoned-users` | Talks to Apple too |
| Google and Apple, external | New: they say who somebody is, where that is on |

The framework stays as it is. The settings are those of Thrive:

- `AUTH_PROVIDER` in `Config.global` is `local` or `local-google-apple`. It is `local` unless you
  say otherwise, also with `mise run run:srv --auth-provider`.
- `HOSTED_GLOBAL_WEBUI_URL` in `Config.global` is where our hosted web UI is.
- The ids and keys go in `Config.project.secret` of each program that needs them. A program that
  has only the fake ones starts, and signing in with Google or Apple then fails.

## What changes in `design`

The three pages get the buttons under their form, next to each other. Each has its icon and the
name, "Google" or "Apple". The account page gets a section for the ways to sign in, and a page
beside it for the password. `design` itself stays as it is.

## What changes in `legal`

Nothing. The terms and privacy policy that [the plan](../plan.md) asks for have to name Google and
Apple.

## Trying it for real

- **Google** has to know the address that people return to. For the instance `dev` that is
  `http://127.0.0.1:8107/app/lifecycle/init/google/ready`. Others have a different port each time,
  so it does not work there.
- **Apple** returns only to an https address on a domain that is registered with it, as far as we
  know. That is `/app/lifecycle/init/apple/ready` on `HOSTED_GLOBAL_WEBUI_URL`. ThoughtForge is not
  hosted yet, so until then that has to be a tunnel to the instance.
- The tests need neither. They have a stand-in for Google and for Apple.

## Tasks, with a pull request for each

1. **Google.** The settings, the buttons, signing up and in, invites, and how a user signs in on
   the account and admin pages.
2. **Apple.** The same for Apple, and revoking what we have when an account is closed.
3. **Ways to sign in.** Connecting Google and Apple, taking a way off again, and adding and changing
   a password.
4. **Keeping up.** The two daily programs, and trying again to revoke.

## Done when

- Somebody signs up with Google on the instance `dev`, signs out, and is in the same account when
  they sign in again. The owner tries this, with their own client.
- The same for Apple, through a tunnel or once ThoughtForge is hosted.
- Somebody with a password connects Google, signs in with it, and takes the password off.
- With `AUTH_PROVIDER=local` there are no buttons, and the use cases refuse.
- Every new use case is in the access table.

## Decisions

- [A user can have several ways to sign in](adrs/several-ways-to-sign-in.md).
- [Everybody returns through one page, which checks a signature](adrs/return-through-one-page.md).

## Not in here

- Signing in from an app on a phone. ThoughtForge has none.
- The picture that somebody has at Google. Users have no pictures yet, and it comes with those.
