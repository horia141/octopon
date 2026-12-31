# ADR: Google and Apple return to the instance itself

## Status

Proposed.

## Context

Google and Apple only send people back to addresses that are registered with them. Thrive has many
instances that come and go, so all of them register the page of the hosted one. That page sends the
person on to where they came from, which is in the `state` that goes along. As anybody could write
one, that has to be signed.

ThoughtForge has no hosted instance.

## Decision

- Each instance registers its own address, `WEBUI_URL`. Nobody is sent on to another one.
- The `state` is only a random value, which is also in a cookie. It has to be the same when the
  person is back. The invite they came from and their timezone are in the cookie as well.
- Apple comes back with a form that its page posts, and the browser sends no cookies with that. So,
  as in Thrive, one page takes the form and sends the browser on to the next, which has the cookie.
  It is the only page that another site may post to.

## Consequences

- There is no signature, and nothing in what comes back can send a person or their code elsewhere.
- Only an instance with a fixed address can have Google, which locally is `dev`.
- Once there are hosted instances that come and go, we need what Thrive has.
