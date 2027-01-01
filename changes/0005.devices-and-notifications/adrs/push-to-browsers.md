# ADR: Notifications are pushed to browsers, with a key of our own

## Status

Accepted (2027-01-01).

## Context

Somebody should hear of something when ThoughtForge is not open. Thrive has settled how in its ADR
0032, and we want the same behaviour. What there is to hear of comes later, with agents. So this is
only about reaching a device.

## Decision

- Each [device](devices-are-only-listed.md) is on or off, and has an address to push to. It is off
  until the user turns it on there, as only then can the browser ask them.
- An address belongs to one device. Whoever turns notifications on in a browser takes it over.
- Switching a device off keeps its address, so that it can be switched on from elsewhere. Signing out
  forgets the address and leaves the device on, so that signing in again brings notifications back.
- The address is a secret. It is not in the log, not in the record of mutations, and never sent out.
- Browsers are reached with Web Push, and a key pair of our own. We only post to the push services
  that we know, over https. The address comes from the browser, so otherwise anybody could have our
  server call what they like.
- If a push service says that a browser is gone, its address is forgotten.
- An address is kept with its channel, which is only Web Push for now.
- What sends is behind a port, with one that sends nothing and one for the tests.
- The service worker shows a notification and opens a page. It keeps nothing, handles no other
  request, and never calls us.
- An instance sends nothing unless it is set up to.

## Consequences

- No account is needed for it anywhere, so it works on a developer's machine too.
- If our key is lost, everybody has to turn notifications on again.
- What a notification says shows on a locked screen. The push services cannot read it, as it is
  encrypted for the browser.
- The first kind of notification has to settle when it goes out, and how we avoid sending it twice.
