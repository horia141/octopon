# The worker

What runs next to an agent, and has it work. There is one for each run that has something to do. The
program that [looks after the runs](../webapi/runs/README.md) starts it, and it stops by itself when there
was nothing to do for a while.

- It gets the run and everything that is said in it from Redis, and says everything there too. It knows
  nothing of the database, and has no way into it.
- The agent is what `AGENT` says: one that only pretends, or Claude, as the agent that Claude Code is. For
  that comes the [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk), with Claude Code in it.
- The agent can do anything that this can. So nothing is in its environment that the agent may not have.
  The key for its model is there, so it can read that.
- What it does is `RunRunner`, in the [framework](../alib/py/framework/README.md). What an agent is asked
  to do is in the use cases of the [core](../core/README.md).
- `octopon/agent_worker/config.py` has what it has to know, which is only about its run. So it has no
  `Config.project`. `main.py` next to it starts it.

## Where it runs

With `--agent-host process`, as `mise run run:srv` has it unless it is told otherwise, a worker is a plain
process, which is enough for an agent that pretends. With `docker`, which Claude always needs, each has a
container of its own:

- `Dockerfile` has what is in there: the tools of the templates and this worker. `image.mise.toml` has
  the tools, and `image.mise.lock` where they come from. After a change to the first, `mise lock --global` in a
  container writes the second. The image is built each time that an instance starts, so a change to this
  code takes a restart.
- A container has no network and no folder of the machine, and is not root. How much it can use is in
  `DockerLimits`, in the framework.
- All that it can get to are two sockets, in a volume of the instance. One is that of Redis, where each
  run has a user of its own. The other is that of `outside.py`, a proxy that leads to the places that
  `AGENT_PLACES` in [`Config.global`](../Config.global) lists, and nowhere else. It is a container too, with the same
  image. The worker puts it on a port, where every program finds it through `HTTPS_PROXY`.
- `mise run test:worker` builds the image, has the pretending agent work in it, and tries to get at what it must
  not.
