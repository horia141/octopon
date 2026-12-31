# Devices and notifications

People see the devices that they use ThoughtForge on. On each they can turn notifications on, which
reach them when ThoughtForge is not open. Both work as in Thrive 1.4, as far as we have what they are
about.

Little is worth a notification yet. The reason to have them now is step D of [the plan](../plan.md):
an agent works for a while, and somebody wants to know when it is done or needs them. That is then
one more kind, and everything else is there.

## What changes in `spec`

### Device, a new concept

- A device is a browser that a user is signed in from. It is theirs: two people who use the same
  browser have a device each.
- It has a name, says what it is, such as "Browser on Windows", and the day it was last used.

### Devices, a new feature

- The account page lists the devices of the user, the last used first, and marks the one they are on.
- A new one is named for what it is, such as "Chrome on Windows". The user can give it another name,
  which it then keeps.
- One that was not used for 90 days leaves the list by itself. Whoever clears their cookies, or
  browses privately, shows up as a new device.
- **It is not a list of where somebody is signed in, and nothing can be signed out from it.** A device
  stays on it after signing out. The page says so.
- Closing the account deletes its devices.

### Notifications, a new feature

- They are off until the user turns them on for a device. The browser then asks whether to allow
  them.
- There is one kind for now: **somebody joined with an invite that you made**. It says who joined
  which organisation, and a click opens its members.
- The user says which kinds they want, for all their devices, and each device is on or off. One device
  can be switched on or off from another.
- After making an invite, ThoughtForge offers once on each device to turn them on. After "Not now" it
  does not ask there again.
- The page of a device can send it a test.
- Signing out on a device stops them there. Signing in again brings them back.
- They work in browsers on computers and on Android. On others, and where the user blocked them, the
  page says why it cannot turn them on.
- An instance has them only if it is set up for them. Without, there are no settings for them, and the
  devices are still there.

### Rules

- Nobody gets a notification about an organisation that they are not an owner of by then
- A notification reaches a browser only for the user who is signed in there
- A notification comes at most once on each device. It can get lost, so nothing may depend on one

## What changes in `stack`

| Component | What changes |
| --- | --- |
| `core` | A part `device` in the module `users`, and a module `notifications` that sends to them |
| `webapi` | Sends a notification right after what it is about |
| `webui` | A service worker, which shows a notification and opens a page on a click. It does nothing else |
| `webapi-notifications` | New, in `src/webapi/notifications-do-all`: every 10 minutes, tries again what could not be sent |
| `webapi-gc` | New, in `src/webapi/gc-do-all`: every day, deletes the devices not used for 90 days, and what was noted about notifications before that |
| Push services, external | New: those of Google, Mozilla, Apple and Microsoft, which bring a notification to a browser |

The framework stays as it is. The settings are those of Thrive:

- `NOTIFICATIONS` in `Config.global` is `noop` or `push`. It is `noop` unless you say otherwise, also
  with `mise run run:srv --notifications push`.
- `WEB_PUSH_PRIVATE_KEY` goes in `Config.project.secret` of the server and of the program that tries
  again. A task makes one. It needs no account anywhere. With `push` and no key, they do not start.

## What changes in `design`

The account page gets two sections, for devices and for notifications, and a page beside it for one
device. The offer is a small box in a corner that can be sent away. `design` itself stays as it is.

## What changes in `legal`

Nothing yet. The privacy policy that [the plan](../plan.md) asks for has to say that we keep which
devices people use, and name the push services.

## What changes in the plan

Its line about devices has signing out on another device in it. Thrive has not got that, and it is a
change of its own to how signing in works. So the line stays in "Later" with only that part.

## Tasks, with a pull request for each

1. **Devices.** Registering them, the list, names, and the program that deletes old ones.
2. **What to notify about.** The settings of the user and of each device, the kind for invites, what
   was sent and what is to be tried again. All of it with nothing that sends yet.
3. **Push.** Sending to browsers, the service worker, turning notifications on, the offer and the test.

## Done when

- Somebody uses two browsers, sees both on the account page, and gives one another name.
- On the instance `dev`, started with `--notifications push`, an owner turns notifications on and
  closes the page. Somebody joins with their invite in another browser, and the notification shows.
  A click on it opens the members. The owner of ThoughtForge tries this, as it goes through the push
  service of a real browser.
- With `NOTIFICATIONS=noop` there is nothing about them to see, and the use cases refuse.
- Every new use case is in the access table.

## Decisions

- [A device is a browser, and the list signs nobody out](adrs/devices-are-only-listed.md).
- [Notifications are pushed right after what they are about](adrs/push-right-after-it-happens.md).

## Not in here

- **Telling somebody that they were invited.** Anybody can make an organisation with any name, and
  invite any address. So a stranger could put a text of theirs on somebody's screen.
- **Phone and desktop apps**, and with them Apple's and Google's own channels for those. ThoughtForge
  has no apps. Where to send to is kept with its channel, so that they can come.
- **iPhones and iPads.** There it takes a site that can be put on the Home Screen as an app, which
  ThoughtForge is not yet.
- **Notifications by email**, and a list of them in ThoughtForge.
- **Setting times.** Thrive's come in the evening. Ours come when something happens.
