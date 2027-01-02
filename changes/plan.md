# Plan

What comes, in what order. A step is planned in detail only when its turn comes, as a change of
its own that has to be approved. Being here approves nothing.

**The goal for now:** a ThoughtForge on a developer's machine, where somebody signs up, creates
an app from a template, and improves it together with an agent.

## Steps

| Step | What it brings | Change |
| --- | --- | --- |
| A. Scaffold | Everything runs and is tested, with almost nothing in it | [0002](0002.scaffold/prd.md), done |
| B. Users and apps | Accounts, organisations with members, and a list of apps | [0003](0003.users-and-apps/prd.md), done |
| Google and Apple | Signing in with them, next to a password | [0004](0004.google-and-apple/prd.md), approved |
| Devices and notifications | Seeing the devices of an account, and what it takes to notify somebody on one | [0005](0005.devices-and-notifications/prd.md), approved |
| Desktop and mobile | ThoughtForge as an app on a Mac, on iPhones and iPads, and on Android | [0006](0006.desktop-and-mobile/prd.md), approved |
| A page for the organisation | Seeing its properties and changing its name, next to its members and invites | [0007](0007.organisation-page/prd.md), done |
| No admin | Owners look after their people, and nobody after all users | [0008](0008.no-admin/prd.md), done |
| In the stores | Packaging and signing those, and a place where ThoughtForge is hosted for them to open | |
| C. App source and templates | An app has a git repository, made from a template. Its files and history can be browsed | [0009](0009.app-source-and-templates/prd.md), done |
| D. Quick edit | Somebody asks an agent for a change, watches it work, and accepts or discards the result. They are notified when it is done or needs them | [0010](0010.quick-edit/prd.md), approved |

After those, each with a plan of its own: a live preview of an app, a template with a server and
a database, suggesting a template, changing an app through its spec, plans that agents carry out,
checking and building apps, and hosting them.

## Later

Known work that is waiting for its time. None of it holds up the steps.

### Accounts

- Resetting a password by email
- Pictures of users, also the one that somebody has at Google
- Signing out on another device

### Organisations

- Closing one, which also deletes its apps
- Emailing an invite

### Machines

- An API, with keys
- An MCP server, with keys and OAuth

## Before anybody else uses it

- Terms and a privacy policy, which name Google and Apple, the push
  services, also Apple's and Firebase for the apps, and that we keep which devices people use
- A limit on how often somebody can try a password, a code or a recovery token
- Deleting the data of a closed account for good
- Forgetting the names and addresses in the log of mutations, once the account is deleted
- Keeping the model key away from the agent's shell
