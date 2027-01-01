# ThoughtForge on the desktop and on phones

ThoughtForge can be opened as a program of its own on a Mac, and as an app on iPhones, iPads and
Android. Each is a thin wrapper around the web UI, with Electron and Capacitor, as in Thrive. All that
a wrapper has of its own is a page for while it loads, and one for when it cannot.

They are to be in the stores soon, so signing in with Google and Apple and notifications work in them, and
not only in a browser. This change does not package them yet: a task starts each one, and it opens an
instance that runs on the machine of a developer.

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
- Signing in with Google and Apple, and connecting them to an account, work in both. The mobile app asks
  through the phone, without a page of theirs. On Android it offers only Google, as Apple has nothing for
  it there. Who has only Apple signs in there once they have added a password.
- Notifications work in both. A click or a tap on one opens its page.

### Device, changed

- A device is a browser, the desktop app or the mobile app. The app and the browser on the same machine
  are two devices.
- The two apps are named for where they run, such as "ThoughtForge on Mac".

### Signing up and in, changed

- The mobile app on Android has no button for Apple.

### Notifications, changed

- They also work in the desktop app and in the mobile app, which the phone or the Mac asks the user to
  allow.
- An instance can be set up for some of these and not for others: browsers, Apple and Android. Where one
  is missing, the page says that it cannot turn them on there.

## What changes in `stack`

| Component | What changes |
| --- | --- |
| `shell` | New, in `src/shell`: the two pages that both have, for loading and for an error |
| `desktop` | New, in `src/desktop`: the desktop app, with Electron |
| `mobile` | New, in `src/mobile`: the mobile app, with Capacitor, and a project each for Xcode and Android Studio |
| `core` | It knows the desktop and mobile apps, next to browsers. It takes what the phone got from Google and Apple, and sends notifications through Apple and Firebase too |
| `webui` | A page `/frontdoor`, which both open first, to say what they are. It asks them to sign in and for notifications |
| Push services, external | Also Apple's for its devices, and Firebase for Android |

The framework stays as it is. As in Thrive:

- `mise run run:desktop` opens the desktop app on an instance that is up, and
  `mise run run:mobile --platform ios` or `android` the mobile one, in a simulator or an emulator. Both
  take `--instance`.
- The mobile app takes Xcode and CocoaPods, or Android Studio, which mise does not install.
- `BUNDLE_ID` in `Config.global` is `io.octopon.app`. People don't see it. It can change until the
  first one is in a store.
- `GOOGLE_IOS_CLIENT_ID` is for Google on an iPhone. Apple goes by `BUNDLE_ID`, and the key that the
  server has for it already.
- `APPLE_PUSH_KEY_ID` and `APPLE_PUSH_PRIVATE_KEY` are for notifications through Apple, and
  `FIREBASE_SERVICE_ACCOUNT` for those on Android, all in `Config.project.secret` of the server. The
  Android app also takes a file `secrets/google-services.json`, and is without notifications if it is
  not there.

## What changes in `design`

The two pages look like the rest: the same colors, light or dark as the device is, and one narrow box
in the middle. `design` itself stays as it is.

ThoughtForge has no logo yet. Until it has, the icon is the letters "TF" in amber on a dark ground.

## What changes in `legal`

Nothing yet. The privacy policy that [the plan](../plan.md) asks for also has to name Apple and
Firebase for notifications. Both stores ask for a policy, so it has to be there first.

## What changes in the plan

It gets a row for this change, and one after it for putting both in the stores, which is a change of its
own.

## Tasks, with a pull request for each

1. **Desktop.** The shared pages, `/frontdoor`, the new kinds of devices, and the desktop app.
2. **Mobile.** The mobile app for iPhones, iPads and Android.
3. **Google and Apple in the mobile app.** Signing up and in, invites, and connecting them to an account.
4. **Notifications in both.** Sending through Apple and Firebase, and turning them on in each.

## Done when

- On a Mac, `mise run run:desktop` opens the instance `dev`. Somebody signs up, quits, opens it again and
  is still signed in.
- The same with `mise run run:mobile`, on an iPhone simulator and on an Android emulator. The owner
  tries all three, as that takes a Mac.
- With the instance stopped, each says so, and goes on once it is back and somebody tries again.
- Each is in the list of devices, by its name.
- Somebody signs in with Google on both phones, and with Apple on an iPhone. The owner tries this, with
  their own keys.
- A test notification reaches both phones with ThoughtForge closed, and a tap on it opens its page. The
  owner tries this too.
- On a Mac, notifications only work in an app that is signed, as Apple does not give them to others. So
  trying that waits for packaging. Until then the page says that it cannot turn them on.

CI tests the JavaScript of both, on Linux. It does not build them, which would take a Mac for one
and minutes for the other.

## Decisions

- [Desktop and mobile are thin wrappers, which share their pages](adrs/thin-wrappers.md).
- [The desktop and mobile apps are devices, known by the same cookie](adrs/apps-are-devices.md).
- [Notifications reach the apps through Apple and Firebase](adrs/push-through-apple-and-firebase.md).

## Not in here

- **Packaging, signing and stores.** It is the next change about these. It takes an address where
  ThoughtForge is hosted, which both open, and a privacy policy.
- **Picking another server**, which Thrive has for those who host it themselves. Nobody does that with
  ThoughtForge yet.
- **Reporting errors** to Sentry, as Thrive does. ThoughtForge does not do that anywhere yet.
- **The desktop app for Windows and Linux.** Thrive has neither.
