---
status: planned
change: "0003"
---

# Invite

An offer to join an [organisation](organisation.md), for one email address. It says which
[role](member.md) the person will get, and can have a note. It is a link that is good for 30 days
and one use.

| Status | Meaning |
| --- | --- |
| `pending` | It can be used |
| `used` | Somebody joined with it |
| `expired` | Nobody used it in time |
| `revoked` | An owner took it back |

Only a pending one can still change. The others stay as a record.
