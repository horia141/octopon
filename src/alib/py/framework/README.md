# The framework

What use cases, entities, storage and services are built on. It knows nothing of the product
built on it, and a check in `tasks/_resources/check/conventions` holds it to that.

It is a copy of the framework of [Thrive](https://github.com/get-thriving/thrive), as it was at
commit `0707e63`, at the same path and with the same name.
[This ADR](../../../../changes/0002.scaffold/adrs/framework-copied-from-thrive.md) says why.

- SQLite is not in it, which also means that its tests run on Postgres alone.
- The ADRs that its comments give a number for, such as ADR 0027, are those of Thrive.
- A fix can move between the two as a patch, in either direction. Update the commit above once
  this copy has everything of a newer one.
