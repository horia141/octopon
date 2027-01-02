# {{name}}

## Where things are

| Place | What it says |
| --- | --- |
| [`spec`](spec/README.md) | What the app does and for whom, with a file for each feature in `spec/features` and each concept in `spec/concepts` |
| [`stack`](stack/README.md) | The components, how they are connected, and what they are made with |
| [`design`](design/README.md) | What everything that people see has in common |
| [`legal`](legal/README.md) | The license, privacy policy and the like |
| [`changes`](changes/README.md) | Each piece of work: what was asked, what was approved, and the decisions made |
| `src` | The code, with a folder for each component |
| `mise.toml` and `tasks` | The tools, and the everyday tasks |

## Working on a change

Every piece of work is a change, with a folder in `changes`. [Its README](changes/README.md) has the
steps. The ones that matter most:

- **Nothing is built before it is approved.** Write the documents, and ask.
- **The spec is updated at approval**, before there is any code, and says what is planned.
- **A change is done when spec, stack, design, legal and code agree.** That goes for the first one too:
  replace "nothing here yet" with what the app is.

## Keeping them together

- `spec`, `stack`, `design` and `legal` say what should be true, and the code what is true. The status of
  each element says whether the two are meant to agree yet. If something is `built` and they disagree, one
  of them has a bug.
- Keep them short. They only have what should survive a rewrite of the code. What can be read from the
  code stays there.
- A concept is something that users have to understand. Not every entity in the code is one.
- Why something is the way it is goes in an ADR of a change, and not in the other folders.
- `legal` is up to the owner. Leave it alone unless you are asked to work on it.
- `README.md` says how to run the app, and how to check it.

## Checking your work

`mise run check` runs the linters and type checkers, and `mise run test` the tests. They are in
`tasks`, and do nothing yet. When you choose a language, add its tools to `mise.toml`, and
have `install`, `check`, `lint:fix` and `test` do what their descriptions say. Give each tool a fixed
version, and packages a lock file.
