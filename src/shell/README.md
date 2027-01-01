# What the desktop and mobile apps share

The two pages that the [desktop app](../desktop/README.md) and the mobile app have of their own. All
the rest is the [web UI](../webui/README.md), which they open from the server.

- `pages/index.html` shows until the web UI is there, and `pages/error.html` when it can't be
  opened. They have the colors of the web UI, and need no server.
- `lib/failure.ts` has why it could not be opened, and what people are told of that.
- What differs between the apps is in a file of each, which the pages import as `#adapter`. `env.d.ts`
  says what is in it.
- `vite.ts` has how the pages are built. The `vite.config.ts` of each app uses it.
- `assets/icon.png` is the icon of both, until there is a logo.
