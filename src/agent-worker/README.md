# The worker

What runs next to an agent, and has it work. There is one for each run that has something to do. The
program that [looks after the runs](../webapi/runs/README.md) starts it, and it stops by itself when there
was nothing to do for a while.

- It gets the run and everything that is said in it from Redis, and says everything there too. It knows
  nothing of the database, and has no way into it.
- The agent can do anything that this can. So nothing is in its environment that the agent may not have.
- What it does is `RunRunner`, in the [framework](../alib/py/framework/README.md). What an agent is asked
  to do is in the use cases of the [core](../core/README.md).
- `octopon/agent_worker/config.py` has what it has to know, which is only about its run. So it has no
  `Config.project`. `main.py` next to it starts it.

So far the agent only pretends, and the worker is a plain process.
