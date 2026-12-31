# The web UI

The app that people use in the browser. So far they can sign up, sign in and out, replace a
forgotten password, create organisations and switch between them.

It is made with [React Router](https://reactrouter.com). The server of the site makes each page, and
calls the [web API](../webapi/srv/README.md) for it, with the
[TypeScript client](../../gen/ts/webapi-client).

- `Config.project` has its settings. What the sites share is in the
  [core](../core/README.md), and is imported as `@octopon/core/…`.
- `app/routes.ts` lists the addresses, and `app/routes` has a file for each.
- `app/sessions.ts` has the session of whoever is signed in, which is a signed cookie. A page that is
  for them asks for `getLoggedInApiClient`, which sends anybody else to sign in.
- The pages for people who are not signed in are in `app/routes/app/lifecycle`.
- The pages for people who are signed in are inside of `app/routes/app/signed-in.tsx`, which has the
  menu. Those of an organisation are in `app/routes/app/organisations/$organisationId`.
- `/healthz` says that the process is up.
