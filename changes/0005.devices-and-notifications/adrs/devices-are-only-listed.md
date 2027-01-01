# ADR: A device is a browser, and the list signs nobody out

## Status

Accepted (2027-01-01).

## Context

Notifications are for a person, but are sent to a device, and each can be on or off. So we have to
know which devices somebody has. Today a sign-in is a token in a cookie that names only the user.
Thrive has settled this in its ADR 0031, and we want the same behaviour.

## Decision

- A device is a browser of one user. It is known by a random id in a cookie of its own, for a year
  from the last visit. There is no other way of telling browsers apart, such as by what is special
  about them.
- The id is a label. Knowing one gives nothing, as it only means something next to whoever is signed
  in.
- A device is registered when a page for signed-in people loads, and again on each new day. So "last
  used" is a day, the user's. If registering fails, that is logged, and the page shows all the same.
- The id goes along as an argument of the use case that registers it, and what the browser is comes
  from its user agent at that moment.
- It is deleted after 90 days without being used. A sign-in lasts less, so it is not signed in any
  more by then.
- **It cannot be removed or signed out from the list.** People read "remove" as "sign out". We cannot
  do that, as the token is good until it runs out, and the device would be back the next day.

What is different from Thrive: we have no apps, so there is no id from a phone and no moving from one
id to another.

## Consequences

- For a lost laptop, this list does not help. Changing the password does not sign it out either.
- Signing out from elsewhere needs the token to name the device, and each request to check it. That
  changes how signing in works, and gets a decision of its own. This list is what it needs first.
- We know something new about people: which browsers they use, and on which day they last did.
