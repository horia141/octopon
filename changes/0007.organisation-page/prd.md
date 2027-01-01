# A page for the organisation

An organisation gets a page of its own, put together as the admin pages of Thrive are: a narrow column
with the places there are, and each is a branch that opens beside it. So its name can be seen and
changed, which [the plan](../plan.md) had for later.

## The page

| Place | What it has | Who |
| --- | --- | --- |
| General | The name, and the day the organisation was created | Every member sees them. Owners change the name |
| Members | What the page Members has now: the members, and for owners the invites under them | As now |

- Members leaves the menu on the left. Organisation is in the menu of the Account button, after Account,
  for the organisation that somebody is in right now. It opens on General.
- Members and invites stay together, as users and invites do in Thrive. A member, an invite and
  inviting somebody open beside them, as now.
- The new name shows at once in the menu, and in the list of organisations.

## What changes in `spec`

**The feature Organisations and members** gets, under Organisations:

- Every member sees its name and when it was created. Owners change the name.

**The concept Member:** an owner can also change the name of the organisation.

## What changes elsewhere

- `stack`, `design` and `legal`: nothing.
- The plan: "Renaming one" leaves the list for later. This change gets a line in the steps.

## Tasks

One, with one pull request.

## Done when

- An owner changes the name, and the menu has the new one without loading the page again.
- A member sees the name and cannot change it, also not by asking the server directly.
- Members and invites work as before, on a computer and on a phone.

## Not in here

- **Closing an organisation**, which also deletes its apps. It stays in the plan for later.
- **More properties**, such as a picture or a description. There is a place for them now.
