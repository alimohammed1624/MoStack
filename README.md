<h1 align="center">MoStack</h1>

<p align="center">Reusable skills that tell coding agents how to delegate, work GitHub, review with runtime evidence and design READMEs.</p>

<p align="center">
  <a href="#the-skills"><img alt="Skills: 4" src="https://img.shields.io/badge/skills-4-0f766e?style=flat-square"></a>
  <img alt="Format: SKILL.md" src="https://img.shields.io/badge/format-SKILL.md-informational?style=flat-square">
  <a href="#install"><img alt="Works with Claude Code, Codex, Cursor, Gemini CLI, Pi and OpenCode" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Gemini%20%C2%B7%20Pi%20%C2%B7%20OpenCode-6e5494?style=flat-square"></a>
  <img alt="Last commit" src="https://img.shields.io/github/last-commit/alimohammed1624/MoStack?style=flat-square">
</p>

<p align="center">
  <a href="#install"><strong>Install</strong></a> ·
  <a href="#the-skills">Skills</a> ·
  <a href="AGENTS.md">Shared AGENTS.md</a> ·
  <a href="docs/codex-exec-swarm.md">Codex swarm guide</a>
</p>

## What it is

MoStack is my stack of reusable skills for coding agents. It captures the
workflows I want agents to follow when coordinating other agents, working
with GitHub and writing READMEs, so I can hand them a task without repeating the operating
instructions every time.

The collection is small and focused. Each skill is built around a job I do in
day-to-day development.

## The skills

| Skill | What it handles |
| --- | --- |
| [**herdr&#8209;agents**](skills/herdr-agents/SKILL.md) | Drive Claude Code, Codex, Cursor Agent and other supported coding agents through Herdr: start work, collect results, recover stalled interactions, follow up. Outside T3 Code only. |
| [**gh&#8209;wrapper**](skills/gh-wrapper/SKILL.md) | GitHub issues, pull requests, custom fields, Projects, cross-repo relationships and PR stacks through the CLI and API. |
| [**iterative&#8209;review**](skills/iterative-review/SKILL.md) | Review changes with Codex GPT-6.2 Sol, or a council of reviewers, using runtime evidence. Report-only by default; iterates on fixes when asked. |
| [**readme&#8209;design**](skills/readme-design/SKILL.md) | Write, restyle and fix READMEs: layout, install commands, real screenshots, privacy and checks on the rendered page. |

Also in the repo:

- [`AGENTS.md`](AGENTS.md): shared agent instructions on communication, task completion, runtime verification, tests and delegation.
- [`docs/codex-exec-swarm.md`](docs/codex-exec-swarm.md): a guide to running a multi-agent swarm by scripting headless `codex exec` runs.

## Install

Clone the collection:

```sh
git clone https://github.com/alimohammed1624/MoStack.git mostack
```

Then symlink each skill directory into your agent's user-level skills directory
(macOS or Linux). Links keep supporting files next to `SKILL.md`, and
`git pull` updates them in place, so keep the checkout where it is.

```sh
cd mostack
skills_dir="$(pwd -P)/skills"

# Choose one destination from the table below.
destination="$HOME/.claude/skills"

mkdir -p "$destination"
for skill in "$skills_dir"/*; do
  [ -f "$skill/SKILL.md" ] || continue
  link="$destination/$(basename "$skill")"
  if [ -e "$link" ] || [ -L "$link" ]; then
    printf 'Skipping existing entry: %s\n' "$link"
    continue
  fi
  ln -s "$skill" "$link"
done
```

Restart your agent or refresh its skills afterwards. Skill loading and
invocation depend on the host agent.

| Agent | User-level skills directory |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills#where-skills-live) | `~/.claude/skills` |
| [Cursor](https://cursor.com/docs/skills) | `~/.cursor/skills` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/#discovery-tiers) | `~/.gemini/skills` |
| [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) | `~/.codex/skills` (or `$CODEX_HOME/skills` if configured); current docs recommend `~/.agents/skills` |
| [Pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/configuration.md) | `~/.pi/agent/skills` (or `$PI_CODING_AGENT_DIR/skills` if configured) |
| [OpenCode](https://opencode.ai/docs/skills/) | `~/.config/opencode/skills` (or `$XDG_CONFIG_HOME/opencode/skills` if configured) |

<details>
<summary><strong>Install notes</strong></summary>

<br>

- Run the script once per agent, changing `destination` each time, to use the skills in several agents.
- The script never overwrites existing files, directories or symlinks.
- Write destinations with `$HOME`, not a quoted `~`, which the shell does not expand.
- If you use the shared `~/.agents/skills` directory, don't also link the same skills into a tool-specific directory that the agent scans.

</details>

### Requirements

- **herdr-agents (outside T3 Code):** Herdr and an installed, authenticated CLI for each coding agent you want to drive. Inside T3 Code, use its V2 orchestration instead; Herdr is not required.
- **gh-wrapper:** The GitHub CLI (`gh`), authenticated with access to the repositories and organization features you want to manage. The `github/gh-stack` extension is optional for stack CLI operations.
- **iterative-review:** Access to Codex with `gpt-6.2-sol` through the host's supported delegation tools, plus the runtime tools the project needs. Outside T3 Code, external Codex sessions use `herdr-agents`; PR work uses `gh-wrapper`.
- **readme-design:** `gh`, authenticated, and Python 3 for the README checks. Chromium or Chrome for the screenshots.

## Skill details

<details>
<summary><strong>herdr-agents</strong>: delegate work through Herdr</summary>

<br>

Gives the driving agent a workflow for briefing another coding agent and
carrying the task through to a usable result. It covers session selection,
prompts, output recovery, follow-up and cleanup.

It applies only outside T3 Code. Agents running inside T3 Code use its V2
orchestration instead of invoking `herdr-agents`. The shared
[`AGENTS.md`](AGENTS.md) also directs those agents to use T3 Code's
collaborative browser for browser verification. Other environments keep their
existing workflows.

It uses the dedicated `agents` session by default. Agents and panes stay open
after results are collected; cleanup is explicit.

Example requests:

- "Use Codex to investigate why this build fails."
- "Use Claude to implement the change, then collect the result."
- "Send a follow-up to the Cursor agent in Herdr."

</details>

<details>
<summary><strong>gh-wrapper</strong>: carry GitHub work through to completion</summary>

<br>

Covers the GitHub operations that go beyond a basic issue or PR command:
organization fields, project membership and board fields, cross-repository
relationships and stacked pull requests. Detailed mechanics live in
[`references/`](skills/gh-wrapper/references), plus a
[guide to screenshots in PR and issue bodies](skills/gh-wrapper/screenshots.md).

It discovers the available fields and options from GitHub, uses a CLI flag when
one exists and falls back to the API when needed. It checks stack relationships
before merging, closing or retargeting a PR, and reports incomplete operations
instead of treating a partial result as done.

Example tasks:

- "Create an issue and add it to the project with the right status."
- "Link these issues as dependencies across repositories."
- "Check this PR's stack before merging it."

</details>

<details>
<summary><strong>iterative-review</strong>: review changes with runtime evidence</summary>

<br>

Asks Codex GPT-6.2 Sol, or an independently scoring council of Sol, Astra,
Opus and Fable when council review is requested, to run the changed
functionality and back its findings with evidence from browser flows, API
requests, commands and state checks. The implementing agent evaluates the
findings and can push back on changes that expand scope, risk regressions or
add unnecessary complexity.

A plain "review X" or "council review X" is report-only: one round, no code
changes. The skill iterates only when you give a round count or score target,
or ask for fixes. An iterative review ends with a full test-suite run, then
creates or updates the PR when one is part of the task.

Example requests:

- "Review PR 222." (report only)
- "Use iterative-review on these changes, then update the PR."

</details>

<details>
<summary><strong>readme-design</strong>: write READMEs that look good and stay honest</summary>

<br>

Turns my README feedback into a repeatable layout: centered text header, real
screenshots, one-line install first and long options folded away. It rules out
generated logos, AI images and private details in text or screenshots.

A bundled [preview script](skills/readme-design/scripts/preview.py) checks jump
links, local files and alt text, then captures the page as GitHub renders it at
phone and desktop width in both themes. Small requests stay small edits.

Example requests:

- "Beautify the readme. Take inspiration from my other repos."
- "Remove the logo from the readme."

</details>

## Approach

- **Discover the current state.** Read available tools, fields, options and relationships instead of relying on remembered assumptions.
- **Follow work through.** Starting an agent or creating an issue is only part of the task; collect the result and check the requested effects.
- **Keep workflows reusable.** Project and organization policy belongs with the project. The skills provide the operating procedure.
