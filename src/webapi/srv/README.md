# The web API

The one server process. It serves each use case of the [core](../../core/README.md) at an address
of its own, such as `/health-check`. Outside of production and staging it describes them at
`/docs`.

- `Config.project` has its settings, and `Config.project.secret`, which is not in git, its real
  keys.
- `octopon/webapi/config.py` has how it configures the framework.
- `octopon/webapi/main.py` starts it, after migrating the database. With `--only-migrate` it only does
  the latter, and with `--only-describe` it only writes its OpenAPI description to a file.
- The [TypeScript client](../../../gen/ts/webapi-client) is generated from that description, with
  `mise run generate-client-code`.
- The source of each app is a git repository in the folder `APP_SOURCES_PATH`, which the server makes. It
  needs `git` 2.32 or later, and does not start without. Back the folder up together with the database.
  What an app is made from is in `TEMPLATES_PATH`, which are our [templates](../../../templates/README.md).
  The program that [finishes apps](../finish-apps-do-all/README.md) makes the source where that failed.
- What happened in the runs of agents is in files in the folder `RUNS_PATH`, and has to be backed up with the
  database too. The program that [looks after runs](../runs/README.md) writes them, and the server only reads
  them, to show a run while it happens. What is new comes through the Redis at `REDIS_URL`. Whoever follows
  a run asks again after a minute, or when the server stops, and misses nothing.
- With `EMAIL_VERIFICATION_STRATEGY=verify`, whoever signs up has to enter a code that is sent to
  their address. `WEBAPI_EMAIL_SENDER=resend` sends it through [Resend](https://resend.com), which
  needs a real `RESEND_API_KEY`, and a `RESEND_FROM_EMAIL` of a domain that is verified there. With
  `noop` nothing is sent. A local instance prints the code instead, which is always the same.
- With `AUTH_PROVIDER=local-google-apple`, people can sign in with Google and Apple too. With the
  fake keys that fails, and `webapi.log` says why. Google needs a client of the kind "web application" from [Google](https://console.cloud.google.com/auth/clients), which
  knows the address `/app/lifecycle/init/google/ready` of the web UI. For the instance `dev` that is
  `http://127.0.0.1:8107/app/lifecycle/init/google/ready`. What the client is called and its secret
  go in `Config.project.secret`, as `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`, with a
  `GOOGLE_REFRESH_TOKEN_ENCRYPTION_KEY` that `openssl rand -base64 32 | tr +/ -_` makes.
- Apple needs three things from
  [Certificates, Identifiers & Profiles](https://developer.apple.com/account/resources), each with
  "Sign in with Apple" on: an app id, a services id that belongs to it, and a key for it. Their ids,
  that of the team and what is in the file of the key go in `Config.project.secret`, as
  `APPLE_SERVICES_ID`, `APPLE_KEY_ID`, `APPLE_TEAM_ID` and `APPLE_PRIVATE_KEY`, with an
  `APPLE_REFRESH_TOKEN_ENCRYPTION_KEY` that is made as that of Google.
- Apple sends people back only over https, to a domain that the services id knows. For a local
  instance that takes a tunnel to its web UI. Give the services id the domain of the tunnel, and
  `/app/lifecycle/init/apple/ready` there as the return address. Then start the instance with
  `mise run run:srv --auth-provider local-google-apple --hosted-global-webui-url https://<domain>`,
  and open it at its own address as always. Whoever knows the address of the tunnel can reach the
  instance while it is up.
- In the [mobile app](../../mobile/README.md#google-and-apple) the phone asks them, which takes more of both.
  Apple knows that app by `BUNDLE_ID` in `src/Config.global`.
- The daily programs that [keep up with Google](../sync-google-user-data-do-all/README.md) and
  [with Apple](../sync-apple-user-data-do-all/README.md), and the one that
  [clears abandoned sign-ups](../clear-abandoned-users-do-all/README.md), need the same keys, each in
  a `Config.project.secret` of its own.
- `/healthz` says that the process is up. `/health-check` says whether the database works, too.
- With `NOTIFICATIONS=push`, people can be sent notifications on their devices. There are three ways to
  reach those, each with keys in `Config.project.secret`. People are offered the ones that have theirs,
  which the server says when it starts. Without any it does not start. With `noop` the use cases about
  notifications are not there.
  - Browsers take `WEB_PUSH_PRIVATE_KEY`. `mise run generate-web-push-key` makes one, and it needs no
    account anywhere. Keep it: with another, everybody has to turn notifications on again.
  - Our apps on the devices of Apple take `APPLE_PUSH_KEY_ID` and `APPLE_PUSH_PRIVATE_KEY`, with the
    `APPLE_TEAM_ID` from above. Make a key with the "Apple Push Notifications service", for both
    sandbox and production. The second is what its file says. An instance with `ENV=local` sends
    to the sandbox, which is what knows an app that is started from Xcode, and others to production.
  - Our app on Android takes `FIREBASE_SERVICE_ACCOUNT`. In the settings of a project in Firebase, make a
    key for a service account, and put the file on one line, in single quotes.
  - [What looks after runs](../runs/README.md) sends those about quick edits, and this only tests. So it
    needs the same keys, in a `Config.project.secret` of its own.
