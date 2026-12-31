# ThoughtForge

A tool to build, iterate on and operate software with AI agents, from a living spec.

It is at its very start: there is nothing to use yet, only the tools to build it with. What it is
to be is in the [spec](spec/README.md), and how work on it goes in [`changes`](changes/README.md).

## Development

Install [mise](https://mise.jdx.dev/getting-started.html), which brings all other tools, and
Docker. Then, in the root of the repository:

```bash
mise trust
mise run install
mise run check
mise run test
mise run run:srv
```

The last one runs ThoughtForge, which is only a server with its databases so far, until you press
Ctrl-C.

[`AGENTS.md`](AGENTS.md) says where things are and how to work on them. It is for people too.

## License

The source is public, under the [Elastic License 2.0](LICENSE). The copyright is
CHM SQRT2 SRL's.
