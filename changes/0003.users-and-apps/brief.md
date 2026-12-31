# What was asked

From the build plan of 30 December 2026:

> **Step B: users and apps.** Plain request and response use cases. No framework changes.
>
> 1. **Sign-up and sign-in** from Thrive: email and password, email verification, password
>    reset. An organisation takes the place of a workspace.
> 2. **Google and Apple sign-in**, behind config so local runs work without them.
> 3. **Account:** profile, UI settings, close account.
> 4. **Organisation members.** New code: invite, load invite, accept, revoke, list, change role,
>    remove, leave. One organisation per user. Roles are owner and member. The last owner cannot
>    be removed or demoted.
> 5. **Machine access:** API and MCP keys and OAuth grants. **Ask:** needed now, or with the API
>    and MCP servers later?
> 6. **Admin and background:** find, load, remove and promote users; clear abandoned sign-ups.
> 7. **Apps:** create (name and description only for now), find, load, update, archive, restore,
>    delete.
>
> **Done when:** two people can join one organisation and see the same apps, and another
> organisation cannot. Every use case has access tests.

Asked about the open questions, the owner answered:

> - Yes, let's take Thrive's design system
> - We can leave the API and MCP for a bit later
> - Invites -- should we go all in and have the org + user N:M relationship. So a user could
>   exist in multiple orgs, or in none if they haven't created one.
> - Let's leave account extras, and google and apple login, as well as the devices management,
>   and notifications for a bit later. Like with API and MCP they are very mechanistic. Update
>   the plan so we don't forget about them, but it's not yet their time

And on seeing the draft:

> I think invites should work the same way self-hosted invites work in Thrive. Where you can see
> a list of them, etc.
