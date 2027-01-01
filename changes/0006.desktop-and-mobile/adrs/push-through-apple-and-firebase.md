# ADR: Notifications reach the apps through Apple and Firebase

## Status

Accepted (2027-01-01). It adds two channels to
[Notifications are pushed to browsers, with a key of our own](../../0005.devices-and-notifications/adrs/push-to-browsers.md).

## Context

The push services of browsers do not reach the desktop and mobile apps. Apple brings notifications to apps
on its devices, and Google to those on Android. Thrive has settled how in its ADR 0032, and built it for
phones. An address is already kept with its channel, so that others can come.

## Decision

- There are two more channels: Apple's, for iPhones, iPads and the Mac, and Firebase, for Android.
- We send to Apple directly. Firebase could do it too, but would still need our key from Apple, and puts one
  more company in between.
- Each channel is offered only where its keys are set. An instance can have any of the three, and `push`
  with none of them does not start.
- Apple has one server for apps that are started from Xcode, and one for those from a store. An instance
  with `ENV=local` uses the first, and others the second.
- An address is the token that the phone or the Mac gives. It is a secret, as that of a browser is, and
  everything else about it is the same: one device has it, and signing out forgets it.
- What a notification opens is a path in ThoughtForge, never an address of another site.

## Consequences

- Apple and Google can read these notifications, unlike those to a browser. So whatever they say about
  an app that somebody builds goes through them. Each kind that comes has to take that into account.
- We have more keys to look after: one from Apple for all of its devices, and an account at Firebase.
- Only an app that is signed for it gets notifications on a Mac, so nobody can try that before we package
  it. Thrive has not built that part yet, so there is nothing to go by.
