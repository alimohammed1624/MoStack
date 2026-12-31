---
name: prove-app
description: >-
  Find or write a project's run guide: how to start the app, sign in, drive it,
  check it and clean up. Use before verifying a change in a running app, when an
  agent can't get the app started, after working out how to run a project that
  has no guide, or when an existing guide turns out to be wrong.
---

# Prove app

Every task that must be checked in the running app starts with the same
question: how do I run this? The first agent to work it out writes it down.

## Use the guide

Look in the project's agent instructions, README and docs for run steps, and
follow them. If a step is wrong, find the right one and correct the guide as
part of the task, asking first if it is in someone else's repository.

## Write the guide

Write one only after you have got the app running yourself. Put it where the
project already keeps run instructions. If there is no such place, or the change
would land in someone else's repository, ask where it should go.

Include only what you ran and saw work:

- **Start:** exact commands, in order, and how long the first start takes.
- **Ready:** the request or page that proves it is up, and what it shows.
- **Private copy:** how to run a second copy beside the shared one. List what
  must differ: project name, ports, data and image tags. Images built under a
  shared tag overwrite the other copy's.
- **Sign in:** which seeded or demo account to use and where its password is
  kept. Never write the password itself.
- **Switch off:** settings that stop real email, messages and payments.
- **Drive:** the main flows worth checking, one line each.
- **Clean up:** commands that remove only what this copy created.
- **Traps:** anything that cost you time.

Keep it under a page. Leave out architecture and anything the code already says.

## Prove the guide

Clean up, then follow the guide from the top exactly as written, in a separate
checkout. Fix whatever fails. Check that cleanup left the shared copy running and
untouched. Then tell the user where the guide is and what you couldn't check.
