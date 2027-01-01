# ADR: Desktop and mobile are thin wrappers, which share their pages

## Status

Accepted (2027-01-01).

## Context

People expect to open a tool they use every day from their dock or their phone. We have one user
interface, the web UI, and few people to keep it up. Thrive has the same need, and its ADR 0015 settled
it after two wrappers, each with pages of its own, had drifted apart.

## Decision

- The desktop app is made with Electron and the mobile app with Capacitor. Each opens the web UI from the
  server. None of the web UI is inside of them, so a new version of it needs no new version of them.
- Their own pages are in one package, `shell`, which both build from. What differs is in a small
  adapter in each.
- Every failure to open the web UI ends on the same page: no connection, no answer in time, and an
  answer of 500 or above. What is below that, such as a page that does not exist, is for the web UI.
- They open `/frontdoor` first, with what they are in its address. The web UI keeps that in a cookie.
  Without one, it goes by the user agent, as before.
- The web UI asks a wrapper only for what a page cannot do by itself: to sign in with Google or Apple
  through the phone, where to send notifications, and what was tapped. Nothing else is open to it. In the
  desktop app, what the main process offers beyond that is only for the app's own pages.
- A wrapper lists what it can do when it opens `/frontdoor`. The web UI asks only for what is on the
  list, so that an older one from a store keeps working.
- Only the server it was started for opens inside of it, and Google and Apple in the desktop app, for
  signing in. Other links go to the browser, and only those for the web and for mail. Anything else
  would let a server open what it likes on the machine.

What is different from Thrive: people cannot pick a server. So a wrapper knows its one server when it is
built, and answers only to pages from there. It handles the back button and the links by itself, which
the web UI does in Thrive.

## Consequences

- Without a connection there is nothing but the error page.
- Anything else that needs the phone takes a new version in the stores, and the web UI has to do without
  it in older ones.
- Apple signs in to the mobile app with the id of the app, and to the web UI with another one. It knows a
  person as the same one in both, as long as both ids belong to the same team at Apple.
- Capacitor's projects for Xcode and Android Studio are in the repository, and an update of Capacitor can
  mean changing them by hand.
- A phone in your hand does not reach an instance on your computer without a tunnel. Simulators and
  emulators do.
