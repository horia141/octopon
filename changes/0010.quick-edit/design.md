# How it looks

An app gets a third place, next to Files and History. What is new in the design system is a conversation.

## The columns

| Apps | The app | Quick edits | A quick edit |
| --- | --- | --- | --- |
| The list, as now | As now, with the place Quick edits first | The open one on top, then those that are over, the newest first. Each has what was asked, who started it, when, and how far it is | The conversation, and what changed |

- **New** in the list of quick edits asks what should change, in one field for a few lines of text. It is not
  there while one is open.
- The page of an app says if one is open, next to the place, so nobody has to go and look.
- On a phone each column is a screen of its own, as everywhere.

## A quick edit

Two sections under each other. Either can be opened beside the other, as sections can everywhere.

### Conversation

- What a member said has their name. What the agent says has none, and is the plain text of the page.
- What the agent does is one line each, such as "Read `README.md`" or "Ran `mise run test`". The line opens
  to show all of it. Many in a row fold into one line that says how many.
- Above the field at the end is what the agent is working through, as a list with what is done, if it made
  one.
- It follows the end as more comes, unless somebody scrolled up. Then a button leads back to the end.
- What was said while it works says "Not read yet" until the agent took it up. If it is stopped
  before that, it says "Not read", and the agent never gets it.
- What it was saying when it was stopped stays, and says that it was cut off.
- A question has its choices as buttons, and a field to say something else.

### What changed

- Which files are different from the app as it is, and how, as a change in History shows it.
- While the agent works, it is as it was when the agent last finished something, and says so.

## What can be done

| It says | The field at the end | The actions |
| --- | --- | --- |
| Waiting to start | Not there | Stop |
| Working | "Say something while it works" | Stop |
| Has a question | For the answer | Stop |
| Ready | "What else should change?" | Accept, Discard |
| Paused | "How should it go on?" | Accept and Discard. At the limit also Go on, which says how much more that can cost |
| Failed | As Paused | Try again, Accept, Discard |
| Accepted, Discarded | Not there | None. An accepted one leads to its change in History |

- Accept is the main action, and is there only if something changed.
- The status is a word, and never only a color. A screen reader is told when it changes, and not of each
  line that the agent writes.
- What it cost so far is small, in the header.

## Notifications

The name of the app, and one sentence: "It is ready to look at", "It has a question", "It reached its
limit" or "Something went wrong". Nothing of what was asked or said is in there, as it can show on a
locked screen.
