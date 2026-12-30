# What was asked

From the build plan of 30 December 2026:

> ThoughtForge is built the way we want projects built with it to be. The repo has its own spec
> and records its changes, from the first pull request.
>
> - **Folders:** `spec` (features and concepts), `stack`, `design`, `legal`, `changes` and
>   `docs/adrs`.
> - **Changes:** each piece of work gets a folder, `changes/000x.name`, with what was asked, a
>   PRD, and a design and ADR where needed. **Ask** for approval before building.
> - **Spec status:** update the spec when a change is approved, and mark each element planned
>   until it is built.
> - **Kept together:** a change is done when spec, stack, design and code agree.
>
> the-anvil has these patterns already, but they are not deeply reviewed and are somewhat out of
> sync. Treat them as a starting point, not as correct. In step A, review them, list what
> disagrees or looks wrong, and propose the version to adopt.

The review was answered with "go with your recommendations". Those included the license and
owner of Thrive, and `features` and `concepts` as folders, with users and rules in
`spec/README.md`.

Then, on seeing the first version:

> We should not have a docs/adrs separate folder. Rather adrs are the sums of adrs recorded in
> changes folders
