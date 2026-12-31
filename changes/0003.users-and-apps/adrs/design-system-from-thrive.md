# ADR: The design system is copied from Thrive

## Status

Accepted (2026-12-31).

## Context

These are the first real screens. Thrive has Strata, a design system made for long lists, side by
side columns and the keyboard. It is about 16,000 lines, and another 12,000 of tests. An app with
its changes, files and agent runs fits such columns well.

## Decision

- Strata is copied to `octopon.core`, at the same paths and with the same names, from Thrive at
  commit `0707e63`: the theme, the sections, the columns, the menus and the keys, with their
  tests.
- It comes in two parts, the look first and the layout later.
- What lists the places and things of Thrive gets ours instead.
- These stay out until something needs them: choosing your own keys, saved filters, publishing
  and sharing, and the history of an item.
- What it is built on comes along: MUI, Emotion and the IBM Plex fonts. All of them can be used
  under our license.

## Alternatives considered

- **Only the look, with simple pages.** Less code now, but the layout would come in step D, when
  every page would have to be made again.
- **A package that both use.** Each change to it would go through a release, and the two products
  would have to agree on it. The same reasons as for the framework.

## Consequences

- Fixes can be moved between the two by hand, as with the framework.
- More code than these few pages need by themselves.
- The two products look alike. Another accent is a change in one file.
