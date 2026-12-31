# Keeping up with Google

A program that gives those who signed up with Google the name and address that they have there by now,
and stops. For those who only connected Google nothing changes.

- The work is `SyncGoogleUserDataDoAllUseCase`, in the [core](../../core/README.md). Each user is on their
  own, so one that fails does not keep the others. The log says why it did.
- Whoever took our access away at Google is not asked about again, until they sign in with it.
- `Config.project` has its settings, and `Config.project.secret`, which is not in git, its real keys.
  They are the same `GOOGLE_…` ones as those of the [server](../srv/README.md).
- `octopon/webapi_sync_google_user_data_do_all/config.py` has how it configures the framework, and
  `main.py` next to it starts it.
- In an instance, pm2 starts it once the server is up, and then every day at 5. The server has to be
  first, as only that migrates the database. `mise run run:dev:logs sync-google-user-data` shows what it
  did.
- An instance with `AUTH_PROVIDER=local` has nothing for it to do.
