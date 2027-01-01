# Keeping up with Apple

A program that checks that Apple still takes what we have for those who sign in with it, and stops.
Apple does not say who they are by now, so their name and address stay.

- The work is `SyncAppleUserDataDoAllUseCase`, in the [core](../../core/README.md). Each user is on their
  own, so one that fails does not keep the others. The log says why it did.
- Whoever took our access away at Apple is not asked about again, until they sign in with it.
- `Config.project` has its settings, and `Config.project.secret`, which is not in git, its real keys.
  They are the same `APPLE_…` ones as those of the [server](../srv/README.md).
- `octopon/webapi_sync_apple_user_data_do_all/config.py` has how it configures the framework, and
  `main.py` next to it starts it.
- In an instance, pm2 starts it once the server is up, and then every day at 6. The server has to be
  first, as only that migrates the database. `mise run run:dev:logs sync-apple-user-data` shows what it
  did.
- An instance with `AUTH_PROVIDER=local` has nothing for it to do.
