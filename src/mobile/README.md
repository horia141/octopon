# The mobile app

ThoughtForge as an app on iPhones, iPads and Android. It is a window around the
[web UI](../webui/README.md), made with [Capacitor](https://capacitorjs.com).

To open it on an instance that is up, in a simulator or an emulator, which it asks you to pick:

```bash
mise run run:mobile --instance <instance> --platform ios
mise run run:mobile --instance <instance> --platform android
```

The first takes Xcode and [CocoaPods](https://cocoapods.org), and the second Android Studio. mise
installs none of them. On a Mac it does have the Ruby for CocoaPods, which goes into that with
`gem install cocoapods -v 1.16.2`.

- `src/adapter.ts` is what the pages from [`src/shell`](../shell/README.md) need of it. They show until the
  web UI is there, and when it can't be opened.
- `capacitor.config.ts` says which server opens inside of it. That is put into the app when it is built, and
  is `HOSTED_GLOBAL_WEBUI_URL`.
- `ios` is the project for Xcode. `ShellViewController.swift` has what we do differently from Capacitor:
  which links open where, and our own page when the server answers with an error.
- `android` is the project for Android Studio. `MainActivity.java` has the same, and the back button.
- The web UI knows what it is in, and what the phone can do for it, as the app opens its page `/frontdoor`
  first.

## Google and Apple

The app asks for them through the phone, with a
[plugin](https://github.com/Cap-go/capacitor-social-login), and the server gets a code from it. An instance
has them with the flags and keys that [the server](../webapi/srv/README.md) needs, and these:

- Google wants to know each app. Make a client of the kind "iOS" for the `BUNDLE_ID`, and one of the kind
  "Android" for the same name, in the same project as that of the server. The second also takes the SHA-1
  of what signs the app, which for a build of your own is in
  `keytool -list -v -keystore ~/.android/debug.keystore -storepass android`.
- `src/webui/Config.project.secret` has the `GOOGLE_CLIENT_ID` of the server, and the one for iOS as
  `GOOGLE_IOS_CLIENT_ID`. That for Android goes nowhere.
- `mise run run:mobile` puts the one for iOS into the project for Xcode too, in `App.local.xcconfig`, as
  Google comes back to an address that is made from it.
- Apple goes by the app id that the services id of the server belongs to. It has to be the `BUNDLE_ID`.
- Apple is not there on Android.

On iPhones and iPads they only work over https, as Capacitor lets no other page use the phone. So a local
instance takes a tunnel to its web UI, and the buttons are off without one:

```bash
mise run run:srv --auth-provider local-google-apple --hosted-global-webui-url https://<domain>
mise run run:mobile --platform ios --hosted-global-webui-url https://<domain>
```

If Google fails on Android, that SHA-1 is the first thing to check.

## Notifications

They come through Apple on an iPhone or an iPad, and through Firebase on Android. The server needs
[its keys](../webapi/srv/README.md) for each, and the app needs this:

- **iPhones and iPads**: the app id has to have "Push Notifications" at Apple, and the app your team in
  Xcode. A simulator gets them only on a Mac with Apple silicon. They take https, as above.
- **Android**: add an app named as `BUNDLE_ID` to the project in Firebase, and put its
  `google-services.json` into `secrets`. Without that file the app is built without notifications, and the
  page of the device says so. An emulator needs Google Play.

```bash
mise run run:srv --notifications push
mise run run:mobile --platform android
```

Then open the device in the account, turn its notifications on, and send a test.

Good to know:

- `BUNDLE_ID`, `PUBLIC_NAME` and `VERSION` in `src/Config.global` are also in the two projects. Change them
  there too.
- To try it on a phone of your own, Xcode needs your team in "Signing & Capabilities". Don't commit that.
  The phone also needs a tunnel to the instance, as above, as it does not reach your computer.
- On an Android emulator, the buttons that copy something do nothing with a local instance. Android only
  lets a page do that over https.

The icons and the first screen come from `assets/logo.png`. To make them again:

```bash
cd src/mobile
pnpm dlx @capacitor/assets@3 generate --ios --android \
  --iconBackgroundColor '#0E1012' --iconBackgroundColorDark '#0E1012' \
  --splashBackgroundColor '#F1EFEB' --splashBackgroundColorDark '#0E1012'
cd ../.. && mise run lint:fix
```
