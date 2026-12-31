# Design of users and apps

ThoughtForge gets Strata, the design system of Thrive. The two look alike, and somebody who knows
one finds their way in the other. [An ADR](adrs/design-system-from-thrive.md) says what is copied.

## What `design` gets

**`design/look.md`**

- Dense and quiet: rows and not cards, thin lines and not shadows.
- One accent, amber, for what is selected, focused or the main action. Teal is for what went
  well, and coral for what is wrong.
- A dark and a light scheme with the same roles for each color. A user follows their device, or
  picks one. Pages for people who are not signed in follow the device.
- IBM Plex: Sans for text, Mono for labels and keys, Serif for the titles of documents. We serve
  the fonts ourselves.
- No color is written in a component. It comes from the theme.

**`design/layout.md`**

- A narrow menu on the left, then columns side by side. What opens from a column opens to its
  right: a list, then an item, then what is in the item.
- When there is no room, the columns furthest from the focused one get narrower, and then fold
  into a thin strip that can be clicked.
- Each column has a header with its title, its actions and a menu for the rest.
- Sections in a column stand under each other. The first one has the item's own fields.
- On a phone there is one column at a time, and the menu is a drawer.

**`design/keyboard.md`**

- Everything can be done from the keyboard, with the keys of Thrive. A strip at the bottom says
  which ones work right now.

## The pages

Signed out, every page is one narrow form in the middle of the window: sign up, sign in, reset
password, recovery token, email code, and the invite.

Signed in:

| Page | First column | Beside it |
| --- | --- | --- |
| Organisations | The user's organisations | Creating one |
| Apps | The organisation's apps. A filter shows the archived ones | An app, or creating one |
| Members | The members, and for owners all the invites under them | A member, an invite, or inviting someone |
| Account | Profile, appearance, closing the account | |
| Admin | All users | A user |

- The menu has Apps and Members, with the organisation's name above them, which switches to
  another. Account is at its bottom. Admin is in the menu only for admins.
- ThoughtForge opens on the apps of the organisation used last. Without one, it shows two ways to
  go on: create an organisation, or open the link of an invite.
- What somebody may not do is not shown to them.
- What cannot be undone asks first. Deleting an app asks for its name to be typed.
- A row in the list of invites has the address, the role and the status. Opening one shows its
  note and when it expires. While it is pending, it also has the link with a button to copy it, and
  a button to revoke it, which asks first. Making an invite opens it.
- The page of an invite says who invited, to which organisation, and the note. For who is not
  signed in it is the form to sign up, with the address filled in and fixed, and a link to sign in.
  For who is signed in it has a button to accept.
- An invite that cannot be used says why: it was used, it expired or it was revoked. If it is for
  another address than that of who is signed in, it says so and offers to sign out.
