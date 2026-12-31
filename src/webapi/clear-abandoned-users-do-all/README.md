# Clearing abandoned sign-ups

A program that deletes the accounts whose address was not verified within 7 days, and stops. An
account that was closed stays, and so does one of an admin. It also tries again to revoke what we have
from Apple, for accounts that were closed in the last 30 days.

- The work is `ClearAbandonedUsersUseCase`, in the [core](../../core/README.md). Each account is
  deleted on its own, so one that fails does not keep the others. The log says why it did.
- `Config.project` has its settings, and `Config.project.secret`, which is not in git, its real keys.
  They are the same `APPLE_…` ones as those of the [server](../srv/README.md).
- `octopon/webapi_clear_abandoned_users_do_all/config.py` has how it configures the framework, and
  `main.py` next to it starts it.
- In an instance, pm2 starts it once the server is up, and then every day at 4. The server has to
  be first, as only that migrates the database. `mise run run:dev:logs clear-abandoned-users`
  shows what it did.
- An instance that does not verify addresses has no sign-ups to clear, and one with
  `AUTH_PROVIDER=local` nothing to revoke.
