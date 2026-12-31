# ADR: Notifications are pushed right after what they are about

## Status

Proposed.

## Context

Thrive has settled how to notify in its ADR 0032. Its notifications are about the evening of a day,
so a program looks every 10 minutes at whose time has come. Ours are about something that just
happened, such as that somebody joined, and later that an agent needs an answer. We want everything
else to be the same.

## Decision

What is the same:

- The user says which kinds they want, and each device is on or off and has an address to push to.
- An address belongs to one device. Whoever turns notifications on in a browser takes it over.
- The address is a secret. It is not in the log, not in the record of mutations, and never sent out.
- Browsers are reached with Web Push, and a key pair of our own. We only post to the push services
  that we know, over https. The address comes from the browser, so otherwise anybody could have our
  server call what they like.
- If a push service says that a browser is gone, its address is forgotten.
- What sends is behind a port, with one that sends nothing and one for the tests.
- The service worker shows a notification and opens a page. It keeps nothing, handles no other
  request, and never calls us.

What is different:

- That there is something to say is noted in the same unit of work as what it is about. So the one is
  never there without the other. It is sent right after that is saved, and whatever goes wrong then
  does not touch what the person did.
- Each device is noted as tried before we send to it. So a program that stops halfway can lose one,
  and never sends it twice.
- What was not sent, or is to be tried again, is up to a program that runs every 10 minutes, for one
  hour. Before each try we look again whether it still concerns the person.
- A push that waits for a browser is dropped after a day.

## Consequences

- One that is sent at once comes within seconds, which agents will need.
- Whoever does something that others hear about waits for the push services, for a few seconds at
  most.
- A new kind is a value, a setting and what it says. Nothing about sending changes.
- If our key is lost, everybody has to turn notifications on again.
- What a notification says shows on a locked screen. The push services cannot read it, as it is
  encrypted for the browser.
