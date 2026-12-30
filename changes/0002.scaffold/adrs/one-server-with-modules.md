# ADR: One server process, with modules

## Status

Accepted (2026-12-30).

## Context

The target design has Users, Apps, AppSource and Builder as services. Running four servers with
calls between them is a lot of work before there is anything to use, but parts that grew
together are hard to split later.

## Decision

- One server process has all four, each as a package in `octopon.core`.
- They call each other only through their public interfaces. A convention check on imports holds
  them to it, as Thrive does for its packages.
- The program that runs agents, AgentWorker, is separate and has its own container, as it runs
  code we do not trust.
- The packages come with the changes that need them. This one only has the check.

## Consequences

- One thing to run and deploy, and one database.
- A module can become a service without untangling it first. A transaction across two modules
  would get in the way of that, so there are none.
