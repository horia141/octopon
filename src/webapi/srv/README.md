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
- With `EMAIL_VERIFICATION_STRATEGY=verify`, whoever signs up has to enter a code that is sent to
  their address. `WEBAPI_EMAIL_SENDER=resend` sends it through [Resend](https://resend.com), which
  needs a real `RESEND_API_KEY`, and a `RESEND_FROM_EMAIL` of a domain that is verified there. With
  `noop` nothing is sent. A local instance prints the code instead, which is always the same.
- `/healthz` says that the process is up. `/health-check` says whether the database works, too.
