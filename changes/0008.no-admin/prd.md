# No admin of the instance

Organisations have owners, who look after those who are in them. That is enough. So the pages at
`/app/admin` go, and with them the idea that one user looks after all the others.

## What is lost

The pages of an organisation do not do what these did. Once they are gone, nobody can, other than in
the database:

- See everybody who has an account.
- Remove the account of somebody else. Everybody can still close their own.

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
- The plan gets a line for this change. "Before anybody else uses it" gets a new one: a way to remove an
  account that misuses ThoughtForge.

## Tasks

One, with one pull request.

## Done when

- `/app/admin` says that there is no such page, and nothing leads there.
- Whoever signed up first can close their account.

## Decisions

- [Nobody looks after all the users of an instance](adrs/no-admin-of-the-instance.md).
