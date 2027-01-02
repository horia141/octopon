# The web UI

The app that people use in the browser. So far they can sign up, sign in and out, replace a
forgotten password, create organisations, switch between them, invite others, create apps, look
through the files and the history of those, and change them with an agent.

It is made with [React Router](https://reactrouter.com). The server of the site makes each page, and
calls the [web API](../webapi/srv/README.md) for it, with the
[TypeScript client](../../gen/ts/webapi-client).

- `Config.project` has its settings. What the sites share is in the
  [core](../core/README.md), and is imported as `@octopon/core/…`.
- `app/routes.ts` lists the addresses, and `app/routes` has a file for each.
- `app/sessions.ts` has the session of whoever is signed in, which is a signed cookie. A page that is
  for them asks for `getLoggedInApiClient`, which sends anybody else to sign in.
- The pages for people who are not signed in are in `app/routes/app/lifecycle`.
- An invite is used on `app/routes/app/lifecycle/invite/$inviteId.tsx`. The pages on the way there,
  such as the one to sign in, have it in their address as `?invite=`, and go on with it.
- The pages for people who are signed in are inside of `app/routes/app/signed-in.tsx`, which has the
  menu. Those of an organisation are in `app/routes/app/organisations/$organisationId`.
- The address of a folder or file of an app ends in its path, as in `/files/file/src/main.py`.
  `appFolder` and `appFile` in the `routes.ts` of the core make it, for names with anything in them.
- A page that shows something as it happens, such as a quick edit, asks a route of its own for it, as in
  `quick-edits/$quickEditId/follow.ts`. That passes on what the web API sends, and a browser asks again
  each time that it ends. Both halves are in the core: `infra/follow-use-case.server.ts` and
  `infra/component/use-event-source.ts`.
- `public/service-worker.js` shows the notifications that the browser gets when no page is open, and
  opens one on a click. The browser takes it as it is, so it is plain JavaScript with no imports. The
  desktop and mobile apps get them from Apple or Google instead. Who gets notifications on which device is in `account.tsx` and `account/devices/$deviceId.tsx`, and
  only with `NOTIFICATIONS=push`.
- `/healthz` says that the process is up.
- `/frontdoor` is where the [desktop](../desktop/README.md) and [mobile](../mobile/README.md) apps come in. They say there what
  they are, and a cookie keeps it until they close. `frontdoor.server.ts` in the core reads it.
