# ADR: An invite is a link, for one email address

## Status

Proposed.

## Context

Thrive's admins invite people to an instance with a link that they send themselves, made for one
email address. Ours invite to an organisation, and the person may have an account already.

## Decision

- An invite is for one email address and one role. An address can have one pending invite for
  each organisation.
- The link has a random id. Owners copy it and send it in their own way. ThoughtForge does not
  email it for now.
- It is good for 30 days and one use, and can be revoked. Whether it is pending, accepted,
  expired or revoked is worked out, and not stored.
- Accepting is one use case, for somebody signed in with that address. Signing up is the same as
  without an invite, and the page comes back to the invite after it. Thrive has a separate sign-up
  for invites, which would not work for who has an account.
- Where email verification is on, the address has to be verified first. The link does not count
  as proof of the address, as the owner may have sent it anywhere.
- Anybody with the link sees the name of the organisation, who invited, and for which address.

## Consequences

- It works without an email service, so also on a developer's machine.
- A link that ends up with the wrong person gives them no access.
- Somebody with an account under another address needs a new invite for that one.
