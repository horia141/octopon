# ADR: A template is a plain copy with a few names filled in

## Status

Accepted (2027-01-01). Continues what the Anvil decided about its templates.

## Context

An app starts from files that work, and the agent goes on from there. They need the name of the app in
many places, and some only take letters and digits.

## Decision

- A template is a folder in `templates`, with a `template.yaml` and its files. Nothing in it runs when an
  app is made.
- Three things are filled in, once: `{{name}}` as people see it, `{{slug}}` such as `my-tool`, and
  `{{package}}` such as `my_tool`. Outside of Markdown the name is always in double quotes, and is
  escaped for that.
- A name that has nothing to make a plain one from, such as one in Japanese, gets `app`.
- The version goes up with every change to a template. A check makes sure of that.
- Tools have fixed versions, and packages a lock file.
- The app knows its template and version in the database, and not in a file.

## Consequences

- What two templates share is there twice.
- Somebody has to update the versions, as nothing does that by itself.
- No app is changed when its template is. ThoughtForge knows which ones are behind.
