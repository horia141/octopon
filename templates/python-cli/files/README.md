# {{name}}

What this is, and who it is for, is in the [spec](spec/README.md).

## Getting started

[mise](https://mise.jdx.dev/) installs the tools and runs the tasks. It asks you to trust
its settings the first time:

```bash
mise trust
mise run install
mise exec -- {{slug}} --help
```

## Everyday tasks

| Task | What it does |
| --- | --- |
| `mise run install` | Install dependencies |
| `mise run check` | Run the linters and type checkers |
| `mise run lint:fix` | Fix what can be fixed automatically |
| `mise run test` | Run the tests |
| `mise run test -- -k version` | Pass arguments on to pytest |
