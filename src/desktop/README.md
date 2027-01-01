# The desktop app

ThoughtForge as a program of its own on a Mac. It is a window around the
[web UI](../webui/README.md), made with [Electron](https://www.electronjs.org).

To open it on an instance that is up, with its data and who is signed in kept with that instance:

```bash
mise run run:desktop --instance <instance>
```

The first time, this downloads Electron.

- `src/main.ts` starts it. `src/open-window.ts` has the window, which shows our own pages from
  [`src/shell`](../shell/README.md) until the web UI is there, and when it can't be opened.
- `src/may-open.ts` says which pages open inside of it. Those are the web UI, and Google and Apple for
  signing in. Other links open in the browser.
- The web UI knows what it is in, and whether it can have notifications, as the app opens its page
  `/frontdoor` first. Notifications are also all that it can ask the app for. `src/preload.ts` has what
  a page gets for that, and `src/notifications.ts` answers, and only to the web UI.
- `assets/icon.png` is its icon, until there is a logo.
- `Config.project` has its settings. They are put into the app when it is built, and so is the address
  of the web UI, which is `HOSTED_GLOBAL_WEBUI_URL`.

It is not packaged yet, so the Mac calls it Electron in some places, such as its menu. Apple also sends
notifications only to an app that is signed. Until then the page of the device says that it can't show any.
