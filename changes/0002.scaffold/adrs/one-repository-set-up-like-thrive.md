# ADR: One repository, set up like Thrive

## Status

Proposed (2026-12-30).

## Context

ThoughtForge has a Python server, two TypeScript sites and later more programs. Thrive has the
same mix, with tools and conventions that work, and the framework comes from there.

## Decision

- Everything is in one repository. mise has the tools and tasks, uv the Python packages and pnpm
  the TypeScript ones.
- Folders, linters, type checks and test conventions are those of Thrive, such as one definition
  per file and `foo.test.py` next to `foo.py`.
- Tools have fixed versions. Thrive has some at `latest`.
- The web UI and the landing page use React Router. The landing page is built into static files.
- What nothing uses is left out, such as the tasks for desktop, mobile and releases.

## Consequences

- Who knows one repository finds their way in the other.
- The conventions can drift apart, as nothing keeps the two in step.
