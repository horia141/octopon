# Deleting what nobody needs any more

A program that deletes what is only in the way, and stops. That is the devices that somebody has not
used for 90 days, and the source of apps that are deleted. The latter mostly goes together with its
app, and is only here if that failed. It is also what quick edits leave: their files and what their
agents remember once they are over, and all of them for an app that is deleted.

- The work is `GCDoAllUseCase`, in the [core](../../core/README.md). Each user is done on their own, so
  one that fails does not keep the others. The log says why it did.
- `Config.project` has its settings. The database and the folders have to be those of the same
  server: with another database, no app would know any of the sources.
- `octopon/webapi_gc_do_all/config.py` has how it configures the framework, and `main.py` next to it
  starts it.
- In an instance, pm2 starts it once the server is up, and then every day at 3. The server has to be
  first, as only that migrates the database. `mise run run:dev:logs gc` shows what it did.
