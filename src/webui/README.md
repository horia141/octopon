# The web UI

The app that people use in the browser. It has one page so far, which shows whether everything
works.

It is made with [React Router](https://reactrouter.com). The server of the site makes each page, and
calls the [web API](../webapi/srv/README.md) for it, with the
[TypeScript client](../../gen/ts/webapi-client).

- `Config.project` has its settings. What the sites share is in the
  [core](../core/README.md), and is imported as `@octopon/core/…`.
- `app/routes.ts` lists the addresses, and `app/routes` has a file for each.
- `/healthz` says that the process is up.
