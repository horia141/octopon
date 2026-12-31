# ADR: Each request says which organisation it is for

## Status

Accepted (2026-12-31).

## Context

Thrive finds the workspace from the user, as there is only one. We need to be told. The
organisation could be in the token, in a "current organisation" stored for the user, or in each
request.

## Decision

- A use case about an organisation takes its id as an argument, next to the others. The token
  says only who the user is.
- These use cases have bases of their own in `octopon/core/config.py`. Before the use case runs,
  the base loads the membership and the organisation, checks the role that the use case asks for,
  and puts both in the context. A use case cannot forget the check.
- Those that only need a user, such as creating an organisation, keep the bases there are.
- Without a membership the answer is that the organisation was not found, the same as for one
  that does not exist.
- In the web UI the id is in the address, as in `/app/organisations/12/apps`. The organisation
  used last is kept in a cookie, and only decides where `/app` goes.

## Alternatives considered

- **In the token.** Switching would need a new token, and somebody who was removed would keep
  access until it expires.
- **Stored for the user.** Two tabs with different organisations would get in each other's way.
- **In a header.** It works, but the generated client would not ask for it, so forgetting it is
  found only when running.

## Consequences

- Links can be shared, and two tabs can have two organisations.
- An agent that uses ThoughtForge later can work in several organisations.
- Every organisation use case reads the membership once more from the database.
- The addresses change if organisations get readable names in them later.
