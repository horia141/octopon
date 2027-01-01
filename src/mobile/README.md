# The mobile app

ThoughtForge as an app on iPhones, iPads and Android. It is a window around the
[web UI](../webui/README.md), made with [Capacitor](https://capacitorjs.com).

To open it on an instance that is up, in a simulator or an emulator, which it asks you to pick:

```bash
mise run run:mobile --instance <instance> --platform ios
mise run run:mobile --instance <instance> --platform android
```

The first takes Xcode and [CocoaPods](https://cocoapods.org), and the second Android Studio. mise
installs neither.

- `src/adapter.ts` is what the pages from [`src/shell`](../shell/README.md) need of it. They show until the
  web UI is there, and when it can't be opened.
- `capacitor.config.ts` says which server opens inside of it. That is put into the app when it is built, and
  is `HOSTED_GLOBAL_WEBUI_URL`.
- `ios` is the project for Xcode. `ShellViewController.swift` has what we do differently from Capacitor:
  which links open where, and our own page when the server answers with an error.
- `android` is the project for Android Studio. `MainActivity.java` has the same, and the back button.
- The web UI knows what it is in, as the app opens its page `/frontdoor` first.

Good to know:

- `BUNDLE_ID`, `PUBLIC_NAME` and `VERSION` in `src/Config.global` are also in the two projects. Change them
  there too.
- To try it on a phone of your own, Xcode needs your team in "Signing & Capabilities". Don't commit that.
  The phone also needs a tunnel to the instance, as it does not reach your computer.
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
