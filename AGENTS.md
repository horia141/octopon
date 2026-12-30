# ThoughtForge

A tool to build, iterate on and operate software with AI agents, from a living spec. It is
built the way projects built with it are to be, starting with how it is described.

## Where things are

| Place | What it says |
| --- | --- |
| [`spec`](spec/README.md) | What the product does and for whom, with a file for each feature in `spec/features` and each concept in `spec/concepts` |
| [`stack`](stack/README.md) | The components, how they are connected, and what they are made with |
| [`design`](design/README.md) | What everything that people see has in common |
| [`legal`](legal/README.md) | The license, privacy policy and the like |
| [`changes`](changes/README.md) | Each piece of work: what was asked, and what was approved |
| [`docs/adrs`](docs/adrs) | The decisions, and why they were made |

## Working on a change

Every piece of work is a change, with a folder in `changes`. [Its README](changes/README.md)
has the steps. The ones that matter most:

- **Nothing is built before it is approved.** Write the documents, and ask.
- **The spec is updated at approval**, before there is any code, and says what is planned.
- **A change is done when spec, stack, design, legal and code agree.**
- If a document has to change after its approval, ask again.

## Keeping them together

- `spec`, `stack`, `design` and `legal` say what should be true, and the code what is true.
  The status of each element says whether the two are meant to agree yet. If something is
  `built` and they disagree, one of them has a bug: find out which before changing either.
- They only have what should survive a rewrite of the code. What can be read from the code
  stays there.
- A concept is something that users have to understand. Not every entity in the code is one.
- Why something is the way it is goes in an ADR, and not in the other folders. Read the ADRs
  for the area you work on. Don't contradict one: write a new one that replaces it, and say so
  in the status of the old one.
- `legal` is up to the owner. Change it only if the approved change says so.
