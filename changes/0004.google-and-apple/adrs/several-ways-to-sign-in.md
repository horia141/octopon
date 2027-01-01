# ADR: A user can have several ways to sign in

## Status

Accepted (2026-12-31).

## Context

Somebody has an account with a password, and later presses the button for Google. Google says that
they have the same address. It would be easy to let them in. But then whoever gets hold of an
address, or of a company's domain, gets into the accounts here too. Thrive has settled this in its
ADR 0017, and we want the same behaviour.

## Decision

- Each way to sign in is a record of its own: a password, Google or Apple. A user can have one of
  each, and can sign in with those that are there.
- What Google or Apple calls the person, their id, says which account is theirs. The address does
  not.
- If there is no account with that id, and there is one with the address, nobody is signed in and
  nothing is created. The message says how that account signs in.
- Connecting one takes a session, on the account page. An account at Google or Apple that another
  user has is refused, and so is a second one of the same kind.
- A way can be taken off as long as another one is left. For Apple, what we have is then revoked.
- A user keeps how they signed up, for good. Only that one may change their name and address later.
  The address is what one signs in with next to a password, so another one must not change it.
- The refresh tokens of both are kept, encrypted. That of Google is for its name and address, and
  that of Apple is to be able to revoke it.

## Consequences

- Somebody who forgot that they used a password gets an answer that helps them. It says how an
  address signs in only to whoever has the address at Google or Apple.
- Somebody can sign up with an address that is not theirs, and so keep its owner from using
  Google. Where addresses are verified that ends after 7 days, when the account is cleared.
- Whoever hides their address with Apple has an account under the address that Apple made up. An
  invite for their real one does not work with it.
- Taking Google off only deletes what we have. Google still lists us as an app that the person
  uses.
