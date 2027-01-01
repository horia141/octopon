# ThoughtForge on the desktop and on phones

ThoughtForge can be opened as a program of its own on a Mac, and as an app on iPhones, iPads and
Android. Each is a thin wrapper around the web UI, with Electron and Capacitor, as in Thrive. All that
a wrapper has of its own is a page for while it loads, and one for when it cannot.

ThoughtForge is not hosted yet, so this is for the machine of a developer: a task starts each one, and it
opens an instance that runs there. Nothing is packaged or put in a store.

"App" already means something in ThoughtForge: what people build with it. So these are always the
desktop app and the mobile app, and "app" alone never means them.

## What changes in `spec`

### Desktop and mobile, a new feature

- The desktop app and the mobile app show the web UI, with everything that it does, apart from what is
  below.
- While the server does not answer, a page says that it is loading. If it cannot be reached, takes too
  long or answers with an error of its own, a page says what is wrong, and can try again.
- Somebody stays signed in when they close it, for as long as in a browser.
- A link to another site opens in the browser.
- On a phone, one screen shows at a time, and on a tablet and a computer the columns are side by side, as
  in a browser. Nothing is under the notch or the bars of the phone. The back button of Android goes
  back a page, and out of ThoughtForge from the first one.
- Signing in with Google and Apple works in the desktop app. The mobile app does not offer it: there
  somebody needs a password, which they can add to their account.
- Neither can get notifications yet. Where these are turned on, it says so.

### Device, changed

- A device is a browser, the desktop app or the mobile app. The app and the browser on the same machine
  are two devices.
- The two apps are named for where they run, such as "ThoughtForge on Mac".

## What changes in `stack`

| Component | What changes |
| --- | --- |
| `shell` | New, in `src/shell`: the two pages that both have, for loading and for an error |
| `desktop` | New, in `src/desktop`: the desktop app, with Electron |
| `mobile` | New, in `src/mobile`: the mobile app, with Capacitor, and a project each for Xcode and Android Studio |
| `core` | It knows the desktop and mobile apps, next to browsers |
| `webui` | A page `/frontdoor`, which both open first, to say what they are |

The framework stays as it is. As in Thrive:

- `mise run run:desktop` opens the desktop app on an instance that is up, and
  `mise run run:mobile --platform ios` or `android` the mobile one, in a simulator or an emulator. Both
  take `--instance`.
- The mobile app takes Xcode and CocoaPods, or Android Studio, which mise does not install.
- `BUNDLE_ID` in `Config.global` is `io.octopon.app`. People don't see it. It can change until the
  first one is in a store.

## What changes in `design`

The two pages look like the rest: the same colors, light or dark as the device is, and one narrow box
in the middle. `design` itself stays as it is.

ThoughtForge has no logo yet. Until it has, the icon is the letters "TF" in amber on a dark ground.

## What changes in `legal`

Nothing. Nobody else gets either of them yet.

## What changes in the plan

It gets a row for this change. "Later" gets a part about the two, with what is
[not in here](#not-in-here).

## Tasks, with a pull request for each

1. **Desktop.** The shared pages, `/frontdoor`, the new kinds of devices, and the desktop app.
2. **Mobile.** The mobile app for iPhones, iPads and Android.

## Done when

- On a Mac, `mise run run:desktop` opens the instance `dev`. Somebody signs up, quits, opens it again and
  is still signed in.
- The same with `mise run run:mobile`, on an iPhone simulator and on an Android emulator. The owner
  tries all three, as that takes a Mac.
- With the instance stopped, each says so, and goes on once it is back and somebody tries again.
- Each is in the list of devices, by its name.

CI tests the JavaScript of both, on Linux. It does not build them, which would take a Mac for one
and minutes for the other.

## Decisions

- [Desktop and mobile are thin wrappers, which share their pages](adrs/thin-wrappers.md).
- [The desktop and mobile apps are devices, known by the same cookie](adrs/apps-are-devices.md).

## Not in here

Thrive has all of these.

- **Packaging, signing and stores.** They need an address to open, which takes hosting.
- **Picking another server**, and checking that it is one of ours. It is for an app that people
  install, and comes with packaging.
- **Google and Apple in the mobile app.** Google refuses to show its page inside of an app on a
  phone, so it takes their own software for phones, and more keys.
- **Notifications in either.** They go through Apple and Google, with keys for each, and not through the
  push services of browsers.
- **Reporting errors** to Sentry. ThoughtForge does not do that anywhere yet.

Also not here, as Thrive has neither: the desktop app for Windows and Linux.
