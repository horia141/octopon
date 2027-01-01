---
status: changing
change: "0004"
---

# Clearing abandoned sign-ups

Accounts whose address was not verified within 7 days are deleted. This happens every day, by
itself. Afterwards the address can sign up again.

An admin cannot be removed, and so stays, verified or not. A closed account stays closed.

It also tries again to revoke what we have from Apple, for accounts that were closed in the last
30 days and where that failed.
