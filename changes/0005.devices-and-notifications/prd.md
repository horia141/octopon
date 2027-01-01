# Devices and notifications

People see the devices that they use ThoughtForge on. On each they can turn notifications on, which
reach them when ThoughtForge is not open. Both work as in Thrive 1.4, as far as we have what they are
about.

Nothing is worth a notification yet. They are for step D of [the plan](../plan.md), where an agent
works for a while, and somebody wants to know when it is done or needs them. This change brings what
it takes to reach a device, and the only notification that there is for now is a test.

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
- Each device is on or off. One device can be switched on or off from another.
- The page of a device can send it a test. That is the only notification for now.
- Signing out on a device stops them there. Signing in again brings them back.
- They work in browsers on computers and on Android. On others, and where the user blocked them, the
  page says why it cannot turn them on.
- An instance has them only if it is set up for them. Without, there are no settings for them, and the
  devices are still there.

### Rules

- A notification reaches a browser only for the user who is signed in there
- A notification can get lost, so nothing may depend on one

## What changes in `stack`

| Component | What changes |
| --- | --- |
| `core` | A part `device` in the module `users`, and a module `notifications` that sends to them |
| `webui` | A service worker, which shows a notification and opens a page on a click. It does nothing else |
| `webapi-gc` | New, in `src/webapi/gc-do-all`: every day, deletes the devices not used for 90 days |
| Push services, external | New: those of Google, Mozilla, Apple and Microsoft, which bring a notification to a browser |

The framework stays as it is. The settings are those of Thrive:

- `NOTIFICATIONS` in `Config.global` is `noop` or `push`. It is `noop` unless you say otherwise, also
  with `mise run run:srv --notifications push`.
- `WEB_PUSH_PRIVATE_KEY` goes in `Config.project.secret` of the server. A task makes one. It needs no
  account anywhere. With `push` and no key, the server does not start.

## What changes in `design`

The account page gets two sections, for devices and for notifications, and a page beside it for one
device. `design` itself stays as it is.

## What changes in `legal`

Nothing yet. The privacy policy that [the plan](../plan.md) asks for has to say that we keep which
devices people use, and name the push services.

## What changes in the plan

Its line about devices has signing out on another device in it. Thrive has not got that, and it is a
change of its own to how signing in works. So the line stays in "Later" with only that part.

## Tasks, with a pull request for each

1. **Devices.** Registering them, the list, names, and the program that deletes old ones.
2. **Sending to a device.** Whether a device is on and where to push to, Web Push, and the settings. It
   can be used through the web API only.
3. **Notifications in the browser.** The service worker, turning them on and off, and the test.

## Done when

- Somebody uses two browsers, sees both on the account page, and gives one another name.
- On the instance `dev`, started with `--notifications push`, somebody turns notifications on in
  one browser and sends it a test from another. It shows with the page closed, and a click on it opens
  ThoughtForge. The owner of ThoughtForge tries this, as it goes through the push service of a real
  browser.
- With `NOTIFICATIONS=noop` there is nothing about them to see, and the use cases refuse.
- Every new use case is in the access table.

## Decisions

- [A device is a browser, and the list signs nobody out](adrs/devices-are-only-listed.md).
- [Notifications are pushed to browsers, with a key of our own](adrs/push-to-browsers.md).

## Not in here

- **Kinds of notifications**, and choosing among them. The first come with agents, in step D. What
  only makes sense with a kind comes with it: noting what was sent, trying again, and offering to
  turn notifications on at a good moment. Thrive decides every 10 minutes whose evening has come. Ours
  are to go out right after what they are about.
- **Phone and desktop apps**, and with them Apple's and Google's own channels for those. ThoughtForge
  has no apps. Where to send to is kept with its channel, so that they can come.
- **iPhones and iPads.** There it takes a site that can be put on the Home Screen as an app, which
  ThoughtForge is not yet.
- **Notifications by email**, and a list of them in ThoughtForge.
