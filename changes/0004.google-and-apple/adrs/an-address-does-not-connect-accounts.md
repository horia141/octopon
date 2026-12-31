# ADR: An address does not connect accounts

## Status

Proposed.

## Context

Somebody has an account with a password, and later presses the button for Google. Google says that
they have the same address. It would be easy to let them in. But then whoever gets hold of an
address, or of a company's domain, gets into the accounts here too. Where an instance does not
verify addresses, an account may also not be of the person who has its address.

## Decision

As in Thrive:

- What Google or Apple calls the person, their id, says which account is theirs. The address does
  not.
- If there is no account with that id, and there is one with the address, nobody is signed in and
  nothing is created. The page says how that account signs in.
- How a user can sign in is a record of its own for each way: a password, Google or Apple. A user
  can have several, also if there is no page to add one yet.

What is different: Thrive's message says that the other way can be added on the account page. Ours
cannot say that before there is such a page.

## Consequences

- Somebody who forgot that they used a password gets an answer that helps them.
- That answer says that an address has an account, and how it signs in, but only to whoever has
  the address at Google or Apple.
- Somebody can sign up with an address that is not theirs, and so keep its owner from using
  Google. Where addresses are verified that ends after 7 days, when the account is cleared.
- Whoever hides their address with Apple has an account under the address that Apple made up. An
  invite for their real one does not work with it.
