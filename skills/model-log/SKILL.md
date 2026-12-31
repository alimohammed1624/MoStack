---
name: model-log
description: >-
  Record how a model behaved and report which models are reliable for what. Use
  when the user corrects, criticizes or praises a model's behaviour, when a
  review finding has been checked, when the user talks about a newly released
  model, when asked how the models are doing, or when updating the model guide in
  AGENTS.md.
---

# Model log

A private log on each machine, at `~/.local/state/model-log/log.jsonl`. It
exists so the model guide in `AGENTS.md` can rest on what happened. Run
`scripts/model_log.py` from this skill's directory.

## Record

```sh
python3 scripts/model_log.py add opus-5.6 assumed --work ops --note "moved data to another disk without asking"
python3 scripts/model_log.py add sol-6.2 reproduced --work review --count 3
```

`--work` is what the model was doing: `coding`, `review`, `research`, `design`,
`writing`, `ops`, `planning` or `other`. It is how the log shows which work suits
which model.

| Event | When |
| --- | --- |
| `reproduced`, `not-reproduced` | You reran a reviewer's finding. Log it against the model that reported it. |
| `assumed` | It acted on a guess it should have asked about. |
| `extras` | It added something nobody asked for. |
| `ignored` | It missed or repeated something the user had already said. |
| `overconfident` | It claimed something that turned out false or unchecked. |
| `unclear` | The user couldn't follow what it wrote. |
| `inelegant` | It worked, but was clumsy or ugly. |
| `accepted` | The user merged, shipped or used a substantial piece of work without correcting it. |
| `good` | The user praised it. |

- Log the model that did it, even when that is you. If you can't tell which
  model it was, don't log.
- A plain question is not a correction. Findings that can't be run, usage limits
  and safety stops are not logged either; the report counts the last two.
- One line per incident. Do it quietly: no announcement, and never before
  fixing the problem itself.
- Keep notes under 140 characters. No names, clients, quotes, paths or secrets.

## Report

```sh
python3 scripts/model_log.py report --since 2026-12-01 --host <ssh-host> --host <ssh-host>
```

This shows what went well and badly for each model and kind of work, and
combines it with T3 Code's history on this machine and each SSH host:
delegated runs that failed and why, and how often the user corrected each lead
model. It prints counts only. Add `--corrections` to list the messages behind
them, which are private: read them for causes, and don't copy them anywhere.

Correction counts come from matching words, so treat them as a pointer to
threads worth reading. Compare rates, not totals, and say when a model has too
few runs to judge.

## When a new model arrives

The user starts using new models straight away. There is no trial period: learn
from real work which jobs suit the model and how to handle it.

1. **Start with what they have heard.** Save each claim with its source and date
   in `private/new-models.md`, beside the `AGENTS.md` their agents load. If there
   is no such private folder, ask where to keep it.
2. **Give it a starting place in the guide.** Propose one line marked
   "unverified": what to try it on and what to watch for. Keep that line out of
   any public copy.
3. **Log real use.** Record what happened, not what the claims led you to expect.
4. **Correct the line.** When the log or the user's reactions say something
   clear, propose which work to give it, how to brief it, and which claims were
   wrong. Once they agree, it joins the table and loses the "unverified" mark.

## Update the guide

Propose changes to the guide with the numbers behind each one, and edit it only
after the user agrees. The user's own judgement of a model outranks the counts.
