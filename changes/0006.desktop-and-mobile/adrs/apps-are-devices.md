# ADR: The desktop and mobile apps are devices, known by the same cookie

## Status

Proposed. It adds to
[A device is a browser, and the list signs nobody out](../../0005.devices-and-notifications/adrs/devices-are-only-listed.md),
which was from before there were any.

## Context

A device is a browser, known by a random id in a cookie. Inside, the desktop and mobile apps are
browsers too, with cookies of their own that stay when they are closed. In Thrive they went by that
cookie at first. Now they send an id of their own: that of the phone, or one that the desktop app keeps
in a file.

## Decision

- Each installed app is a device, next to the browsers on the same machine.
- It is known by the cookie, as a browser is. It sends no id of its own.
- What it is comes from `/frontdoor`, and not from its user agent.
- The mobile app is left out of Android's backups. Otherwise a new phone that is set up from the old one
  would have the same cookie, and be the same device.
- The rest stays: when a device is registered, when it is deleted, and that nothing can be signed out from
  the list.

## Consequences

- We need no way to move a device from one id to another, as Thrive does.
- Whoever installs the app again shows up as a new device. In Thrive, an Android phone stays the same one.
- An iPhone that is set up from the backup of another may bring the cookie along, as far as we know. The
  two are then one device in the list, until somebody installs the app again on one. In Thrive they are
  two.
- If notifications on phones need more than this, the id can change then.
