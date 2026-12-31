# ADR: Invites work as on a self-hosted Thrive

## Status

Accepted (2026-12-31).

## Context

On a self-hosted Thrive, admins invite people to the instance with a link that they send
themselves, made for one email address. They see all the invites and what became of each. Ours
invite to an organisation, and the person may have an account already.

## Decision

What is the same:

- An invite is for one email address, with an optional note. An address can have one pending
  invite, which is for each organisation here.
- The link has a random id. Who invites copies it and sends it in their own way. ThoughtForge does
  not email it for now.
- It is good for 30 days and one use. It is `pending`, `used`, `expired` or `revoked`, which is
  worked out and not stored.
- The list has all of them, the newest first, whoever made them. A pending one can be revoked.
  What was used, expired or revoked stays in the list and cannot be brought back.
- Somebody new signs up on the page of the invite, with its address, and nothing else is needed.
- Anybody with the link sees who invited, for which address, and the note.

What is different:

- It is for an organisation, and owners deal with it where in Thrive admins do. It has the role
  that the person will get, and its page names the organisation.
- Somebody with an account signs in and accepts, instead of signing up. So using an invite is a
  use case of its own. The page of the invite runs it right after signing up, and in Thrive the
  two are one.
- Where email verification is on, the invite is used once the code was entered, and not before.
  The link does not count as proof of the address, as the owner may have sent it anywhere.

## Consequences

- It works without an email service, so also on a developer's machine.
- A link that ends up with the wrong person gives them no access where verification is on. Without
  it, they can sign up with the address of the invite, as in Thrive.
- If something fails between signing up and joining, the person has an account and an invite that
  still works.
- Somebody with an account under another address needs a new invite for that one.
