# Deleting what nobody needs any more

A program that deletes what is only in the way, and stops. So far that is the devices that somebody has
not used for 90 days.

- The work is `GCDoAllUseCase`, in the [core](../../core/README.md). Each user is done on their own, so
  one that fails does not keep the others. The log says why it did.
- `Config.project` has its settings.
- `octopon/webapi_gc_do_all/config.py` has how it configures the framework, and `main.py` next to it
  starts it.
- In an instance, pm2 starts it once the server is up, and then every day at 3. The server has to be
  first, as only that migrates the database. `mise run run:dev:logs gc` shows what it did.
