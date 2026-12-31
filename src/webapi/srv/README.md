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
- `/healthz` says that the process is up. `/health-check` says whether the database works, too.
