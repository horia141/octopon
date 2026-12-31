# Signing in with Google and Apple

People can use the account they have at Google or Apple, instead of a password. It works as in
Thrive. An instance only has it if it is set up for it, and a developer's machine is not.

## What changes in `spec`

### Signing up and in

- Where an instance has Google or Apple, the pages for signing up, signing in and an invite have a
  button for each.
- The first time, it creates an account. After that it signs in to that account, also when the
  person has changed their address at Google or Apple.
- There is no password then, and no recovery token. The page for a forgotten password says so.
- The name and address come from Google or Apple. Apple gives the name only the first time, and if
  there is none, the name is the start of the address. It can be changed on the account page.
- An address that Google or Apple has verified needs no code from us.
- If an account has the address already, nothing is created or connected. The person is told how
  that account signs in.
- An invite works too: whoever signs up from its page is then in the organisation. The address has
  to be that of the invite, as always.
- Whoever changes their mind at Google or Apple is back on the page to sign in.

### Account

- The page says how the person signs in: with a password, Google or Apple.
- Closing the account also tells Apple that we are done with it. If Apple cannot be reached, the
  account is closed all the same.

### Clearing abandoned sign-ups

- The daily program also tries again to tell Apple about accounts closed in the last 30 days, where
  that failed.

### Rules

- An account at Google or Apple belongs to one user, and stays with a closed account as the address
  does.
- Having the same address is never enough to get into an account.

## What changes in `stack`

| Component | What changes |
| --- | --- |
| `core` | The parts of `users` that talk to Google and Apple |
| `webapi-clear-abandoned-users` | Talks to Apple too |
| Google and Apple, external | New: they say who somebody is, where that is on |

The framework stays as it is. `AUTH_PROVIDER` in `Config.global` says what an instance has:

| `AUTH_PROVIDER` | Passwords | Google | Apple |
| --- | --- | --- | --- |
| `local`, unless you say otherwise | Yes | | |
| `local-google` | Yes | Yes | |
| `local-google-apple` | Yes | Yes | Yes |

Thrive has the first and the last. The one in between is new, as Apple does not work on a
developer's machine, and Google does. The keys go in `Config.project.secret`. A program that needs
one and has only the fake one does not start.

## What changes in `design`

The three pages get the buttons under their form, next to each other, as in Thrive. Each has its
icon and the name, "Google" or "Apple". `design` itself stays as it is.

## What changes in `legal`

Nothing. The terms and privacy policy that [the plan](../plan.md) asks for have to name Google and
Apple.

## Trying it for real

- **Google** needs a client from its console, with
  `http://127.0.0.1:8107/app/lifecycle/init/google/create-or-login-user` as an address it may
  return to. That is the instance `dev`. Others have a different port each time, so it does not
  work there.
- **Apple** needs a paid developer account. As far as we know it also returns only to an https
  address on a domain that is registered with it. Thrive gets around that by sending everybody
  through the hosted Thrive. ThoughtForge is not hosted, so there it can only be tried through a
  tunnel, or once it is.
- The tests need neither. They have a stand-in for Google and for Apple.

## Tasks, with a pull request for each

1. **Google.** `AUTH_PROVIDER`, the buttons, signing up and in, invites, and what the account page
   says. `mise run run:srv` gets `--auth-provider`.
2. **Apple.** The same for Apple, telling it when an account is closed, and trying that again.

## Done when

- Somebody signs up with Google on the instance `dev`, signs out, and is in the same account when
  they sign in again. The owner tries this, with a client of their own.
- The same for Apple, with the stand-in only. It is tried for real before ThoughtForge is hosted,
  and the plan gets that.
- With `AUTH_PROVIDER=local` there are no buttons, and the use cases refuse.
- Every new use case is in the access table.

## Decisions

- [An address does not connect accounts](adrs/an-address-does-not-connect-accounts.md).
- [Only what Apple requires is kept](adrs/keep-only-what-apple-requires.md).
- [Google and Apple return to the instance itself](adrs/return-to-the-instance-itself.md).

## Not in here

- Connecting Google or Apple to an account that there is, taking them off again, and adding a
  password. What is stored allows it. They stay in the plan.
- Signing in from an app on a phone, and pictures from Google.
