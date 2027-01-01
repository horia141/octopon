# ADR: Everybody returns through one page, which checks a signature

## Status

Accepted (2026-12-31).

## Context

Google and Apple send people back only to the addresses that are registered with them, and Apple
only over https. Hosted instances will come and go, and a developer's machine has no such address.
Thrive has settled this in its ADR 0028, and we want the same behaviour.

## Decision

- There is one page for each, `/app/lifecycle/init/google/ready` and
  `/app/lifecycle/init/apple/ready`, on the hosted web UI. It sends the person on to the instance
  that they came from. A local instance uses its own for Google.
- Where to go next is in the `state` that goes along. The server signs it, with a key made from
  the secret that it has for Google or Apple. The page follows only one that is signed.
- As a second check, it goes on only to the hosted web UI, or locally to its own.
- The `state` is also in a cookie of the browser that started, and the two have to be the same.
- Apple's page is the only one that another site may post to, as Apple sends people back with a
  form.

Thrive also lets it go on to the instances that it has at its host. We have none, so that is not
here.

## Consequences

- Nobody can write a `state` that sends somebody's code to a site of their own.
- Whoever has the secret for Google or Apple could sign one. They could use the codes anyway.
- Before ThoughtForge is hosted, trying Apple takes a tunnel to the instance, whose address is then
  `HOSTED_GLOBAL_WEBUI_URL`.
- When there are hosted instances of branches, the second check has to know them.
