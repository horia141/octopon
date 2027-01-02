# Looking after runs

A program that looks after the runs of agents, and is always on. It starts a [worker](../../agent-worker/README.md)
for each run that has something to do, saves what the worker says, and stops it again. Without it agents do
not work, and everything else does.

- It takes no requests. What people ask for is in the database, where it looks every second, and what
  workers say comes through Redis.
- What it does is `RunKeeper`, in the [framework](../../alib/py/framework/README.md). What an agent is asked
  to do, and what becomes of its work, is in the use cases of the [core](../../core/README.md).
- It has no state of its own. When it starts, it goes on with the runs that there are. Several of it can be
  up, as each run has only one at a time.
- A worker that is gone, or says nothing for a minute, is replaced. The next one starts from what was last
  finished. If that goes away too, the run failed. One that does not stop half a minute after it was told
  to is killed. How fast all of this goes is `RunKeeperPace`.
- When it starts, and then every minute, it stops workers that no run has any more, such as of an app that
  was deleted.
- When an agent is done, asks something or cannot go on, whoever said something last is sent a notification,
  unless they have the quick edit in front of them. With `NOTIFICATIONS=push` it needs the keys for that, which are
  those of [the server](../srv/README.md).
- `Config.project` has its settings. The database, the Redis, and the folders of the sources and of the runs
  have to be those of the same server.
- `octopon/webapi_runs/config.py` has how it is set up, and `main.py` next to it starts it.
- In an instance, pm2 starts it once the server is up, as only that migrates the database.
  `mise run run:dev:logs runs` shows what it does, and what the workers say.

`AGENT` says what the agent is. For Claude put a key of the [Claude Console](https://platform.claude.com) in
`Config.project.secret`, as `ANTHROPIC_API_KEY`, and run `mise run run:srv --agent claude`. That key pays for
what agents do, and they can read it, so use one of your own with a limit. `AGENT_MODEL` is the model, as
Claude Code calls it. What a quick edit may cost is in [`Config.global`](../../Config.global).

`AGENT_HOST` says where workers run. With `process` they are plain processes, which stop together with
this. Claude does not start with that, as nothing keeps such a process from anything that this
program can do. With `docker` each is in a container, which goes on when this stops, and is found again. For
that it runs the `docker` command, which it needs on its path. [The README of the
worker](../../agent-worker/README.md#where-it-runs) has the rest.
