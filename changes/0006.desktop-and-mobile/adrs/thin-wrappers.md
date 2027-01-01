# ADR: Desktop and mobile are thin wrappers, which share their pages

## Status

Proposed.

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
- A page from the server cannot ask anything of a wrapper. In the desktop app, what the main process
  offers is only for the app's own pages.
- Only the server it was started for opens inside of it, and Google and Apple in the desktop app, for
  signing in. Other links go to the browser, and only those for the web and for mail. Anything else
  would let a server open what it likes on the machine.

What is different from Thrive: people cannot pick a server. So we know the one server when a wrapper is
started, and the web UI needs no Capacitor in it: the wrapper itself handles the back button and the
links. In Thrive the web UI does both.

## Consequences

- Without a connection there is nothing but the error page.
- What the web UI cannot do in a browser, it cannot do here either. Anything that needs the phone, such as
  notifications, will take a way for the two to talk, and a decision about it.
- Capacitor's projects for Xcode and Android Studio are in the repository, and an update of Capacitor can
  mean changing them by hand.
- A phone in your hand does not reach an instance on your computer without a tunnel. Simulators and
  emulators do.
