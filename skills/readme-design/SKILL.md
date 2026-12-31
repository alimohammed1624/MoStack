---
name: readme-design
description: Use when creating, rewriting, restyling, cleaning up or fixing a README, including when the user says "beautify the readme", "make it pretty", or "make it like my other repos", or asks to add screenshots, a demo video, badges or install instructions to one, or to remove a logo or section from one. Covers structure, tone, install commands, media, privacy and checking the rendered page.
---

# README design

Write a page that shows a stranger what the project is, proves it works and
gets them running, in that order. Keep it short and factual.

## Before writing

1. **Match the scope of the request.** "Remove the logo" or "add a video" is a
   small edit; leave the rest of the page alone. Redesign only when asked to
   write, rewrite, restyle or beautify. Don't touch code, skills or other docs
   unless the request covers them.
2. **Read the project.** Take commands, flags, platforms, versions and limits
   from the code, manifests, CI and releases, not from the old README. Never
   document a feature or install path that doesn't exist yet.
3. **Read the reference READMEs.** If the user says "like my other repos", read
   the current versions on GitHub; local checkouts may be stale. Good examples:
   [cpatop](https://github.com/alimohammed1624/cpatop),
   [waytty](https://github.com/alimohammed1624/waytty),
   [termium](https://github.com/alimohammed1624/termium),
   [corral-tui](https://github.com/alimohammed1624/corral-tui) and
   [selene](https://github.com/alimohammed1624/selene). Copy their structure,
   not their wording. If the repo has its own README style guide, follow that.

## Pick the shape

| Project | Shape |
| --- | --- |
| App, CLI, library | Full layout below. Start from [template.md](references/template.md) and drop what doesn't apply: no release, CI or license means no badge or section for it. |
| Collection (skills, explainers) | Same header, then a table with one row per item. Keep the user's item order. |
| Internal service or client work | Plain title, one line on what it is, a small table of services if there are several, env setup and run commands. Skip badges and hero. |

## Layout

1. **Header, centered:** text `<h1>`, one-sentence tagline, one row of
   `flat-square` badges, then jump links separated by ` · ` with the first
   useful action in bold.
2. **Status**, only if it matters: `> [!IMPORTANT]` for a prototype,
   `> [!NOTE]` for "unofficial" and similar. It can go before or after the hero.
3. **Hero:** one real screenshot or recording at full width, with a `<sub>`
   caption saying what it shows.
4. **What it is:** a short paragraph, then up to about six bullets with bold
   lead-ins.
5. **Install**, then **Usage**, then whatever the project needs: keys,
   screenshots, configuration, known limits, development, license.

Everything a first-time user needs stays visible. Put installer options, manual
downloads, source builds, full flag lists and extra screenshots in `<details>`
with a descriptive bold summary. Never hide limits that affect a first run.

## Install

- Lead with the one-line `curl -fsSL … | sh` when the project ships an install
  script. A secondary route, such as `compose.yaml` or `cargo install`, comes
  after it.
- If a user-facing binary has no such script, say so and suggest adding one.
  Don't invent the command.
- **Apps you clone and run:** lead with clone, install and start in one block,
  then the URL or window to expect.
- Document only the intended way to run the project. If that is Docker, remove
  the bare `uv` or `bun` instructions.
- Put requirements before the first command and the expected result after it.
- If a documented command is broken, leave it out and tell the user. Don't fix the
  code unless asked.

## Logos and images

- **No generated logos or wordmarks.** Use a text title. This includes SVG
  lettering of the project name. Use a logo or cover only if the user asks for
  one or the project already has its own that they chose.
- **No AI-generated images.** Hand-written or programmatic SVG diagrams are fine
  where they explain something. Use Mermaid rather than ASCII diagrams.
- **Use real captures** of the running project. Retake them when the UI changes,
  and add them as features land on a longer build.
- **Capturing:** save to `docs/screenshots/`. For a web app, drive the running
  app to a state that shows its main job, then capture at about 1440×900 and 2×
  scale. For a terminal app, use a real terminal and give its size in the
  caption. Capture both themes only if the app has both.
- **Video:** GitHub plays an animated GIF or WebP inline. Link the full MP4 next
  to it. Keep the clip short and on one task.
- When asked to remove a logo, keep the screenshots and demos, replace it with a
  text `<h1>`, and delete the image and its generator if nothing else uses them.

## Privacy

Check text **and pixels**. Screenshots and recordings must not show any part of
an email address, API key or token. Use the app's privacy mode or demo data;
otherwise retake the capture.

Leave out server IPs, internal hostnames, private paths and deployment details.
Name the deploy workflow or command instead. Include credentials only for seeded
demo accounts, and only when asked.

If a secret is already committed, removing it from the README doesn't remove it
from history. Tell the user so they can rotate it.

## Writing

- Say what it does and where it works. "A Wayland compositor whose output is
  your terminal" beats "a powerful, modern solution".
- Present it as the product it is, not a test project or an experiment log.
- Leave out inspiration credits, research notes and links to internal working
  docs. Keep credits a license requires, and factual dependencies.
- Cut any section that doesn't help someone understand, install or use it.

## Markup that holds up on GitHub

- **Names in tables:** a narrow first column breaks at hyphens. Use `&#8209;` in
  the visible label, as in ``[**gh&#8209;wrapper**](…)``, and drop low-value
  columns. Never use it in anything meant to be copied.
- **Commands:** fenced blocks with a language tag and no `$` prompt. Long
  commands don't fit in table cells.
- **Inside `<details>`:** leave a blank line after `<summary>`, or the Markdown
  won't render.
- **Badges:** three to five that inform: release, CI, platform, language,
  license. Link the ones with a source, and give each one alt text.
- **Theme-dependent images:** `<picture>` with a `prefers-color-scheme: dark`
  source.

## Check the result

Run the bundled script from the target repo. It sends the README text to
GitHub's Markdown API through `gh`, so for a repo that isn't hosted on GitHub,
ask first.

```sh
python3 <skill-dir>/scripts/preview.py README.md --out "$(mktemp -d)"
```

It reports broken jump links, missing local files, images without alt text and
leftover template comments, then takes screenshots at phone and desktop width in
both themes, with every `<details>` opened. Fix the errors, then **look at the screenshots**: the header, every
table and every image. Passing the checks doesn't mean the page looks right.

Then:

1. Check every feature claim, the tagline included, against the code or the
   running app.
2. Run the first install or usage command as written, somewhere disposable. If
   you can't, say so.
3. Look at every screenshot and video frame for private data.
4. Remove references to anything you deleted, including badge counts and jump
   links.

Commit, push or open a PR only when the user asked for it. In the reply, say what
changed and what you checked, briefly.
