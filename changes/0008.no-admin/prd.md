# No admin of the instance

Organisations have owners, who look after those who are in them. An admin above them belongs to a
product that people host themselves, which ThoughtForge is not. So the pages at `/app/admin` go, and
with them the idea that one user looks after all the others.

Only those pages show everybody who has an account, and close the account of somebody else. Nobody
needs that today. Whoever runs ThoughtForge can do it in the database.

## What changes in `spec`

- **The feature Administration** goes.
- **The concept User:** no user is an admin of the instance. The first who signs up is like any other.
- **The feature Clearing abandoned sign-ups:** it clears everybody who did not verify their address in
  time. There is no admin to keep.
- **The README:** the admin leaves the kinds of users, and the rules about them go. They are that an
  admin cannot be removed or close their account, that the first member becomes the owner when an
  admin removes the only one, and that an admin does not see the organisations of others.

## What changes elsewhere

- `stack`, `design` and `legal`: nothing.
- The code: the two pages, the four use cases behind them, and the role of a user, also in the
  database. Who is an admin now becomes a user like any other, and keeps their account.
- The plan gets a line for this change.

## Tasks

One, with one pull request.

## Done when

- `/app/admin` says that there is no such page, and nothing leads there.
- Whoever signed up first can close their account.

## Decisions

- [Nobody looks after all the users of an instance](adrs/no-admin-of-the-instance.md).
