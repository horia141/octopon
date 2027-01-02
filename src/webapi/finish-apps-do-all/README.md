# Finishing apps

A program that makes the source of apps that are not ready, and stops. An app is saved before it has
its source. If something goes wrong in between, such as a full disk or a server that stops, this is what
gets it done without anybody asking. It also does it for the apps from before they had any source, and it puts
quick edits that somebody accepted in their apps, if that did not work right away.

- The work is `FinishAppsDoAllUseCase`, in the [core](../../core/README.md). Each app is done on its own,
  so one that fails does not keep the others. The log says why it did, and it is tried again next time.
- `Config.project` has its settings. The database and the folder of the sources have to be those of
  the same server.
- `octopon/webapi_finish_apps_do_all/config.py` has how it configures the framework, and `main.py` next
  to it starts it.
- In an instance, pm2 starts it once the server is up, and then every hour. The server has to be first,
  as only that migrates the database. `mise run run:dev:logs finish-apps` shows what it did.
