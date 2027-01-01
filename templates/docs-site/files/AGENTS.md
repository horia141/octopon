# {{name}}

A website made from Markdown files.

## Where things are

| Place | What it says |
| --- | --- |
| `src/docs/pages` | The pages of the site |
| `src/docs/mkdocs.yml` | The settings of the site |
| [`spec`](spec/README.md) | What the site covers and for whom, with a file for each feature in `spec/features` and each concept in `spec/concepts` |
| [`stack`](stack/README.md) | The components, how they are connected, and what they are made with |
| [`design`](design/README.md) | How the pages are written, and how they look |
| [`legal`](legal/README.md) | The license, the licenses of what it uses, and privacy |
| [`changes`](changes/README.md) | Each piece of work: what was asked, what was approved, and the decisions made |
| `mise.toml`, `root.mise.toml` and `tasks` | The tools, and the everyday tasks |

## Working on a change

Every piece of work is a change, with a folder in `changes`. [Its README](changes/README.md) has the
steps. The ones that matter most:

- **Nothing is built before it is approved.** Write the documents, and ask.
- **The spec is updated at approval**, before there are any pages, and says what is planned.
- **A change is done when spec, stack, design, legal and the pages agree.** That goes for the first one too:
  replace "nothing here yet" with what the site is.

## Keeping them together

- `spec`, `stack`, `design` and `legal` say what should be true, and the site what is true. The status of
  each element says whether the two are meant to agree yet. If something is `built` and they disagree, one
  of them has a bug.
- Keep them short. `spec` says which topics the site covers and why, and the pages have the text itself.
  Don't repeat one in the other.
- A concept is something that readers have to understand. Not every word on a page is one.
- Why something is the way it is goes in an ADR of a change, and not in the other folders.
- In `legal`, keep the facts true, such as when a change adds a package, or has pages load something
  from another site. The license is up to the owner: don't choose or change it unless you are asked
  to.
- `README.md` says how to work on the site.

## The pages

- Each Markdown file in `src/docs/pages` is a page. Its title is the first heading, and
  folders become the sections of the menu.
- Link to another page by its file, such as `[Setup](guide/setup.md)`, so that the tests
  can check it.
- Don't make up facts. If you don't know something that a page needs, leave it out and say
  so at the end.

## Checking your work

`mise run check` runs the linters, `mise run lint:fix` fixes what it can, and `mise run test` builds the
site and fails on broken links. `mise run install` has to come first. `mise run run:docs` is
for people: it runs until it is stopped.
