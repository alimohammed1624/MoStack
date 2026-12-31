#!/usr/bin/env python3
"""Record model behaviour and report it alongside T3 Code history. Stdlib only."""
import argparse
import collections
import datetime
import json
import pathlib
import re
import sqlite3
import subprocess
import sys

LOG = pathlib.Path.home() / ".local/state/model-log/log.jsonl"
T3 = pathlib.Path.home() / ".t3/userdata/statev2.sqlite"
EVENTS = ["reproduced", "not-reproduced", "assumed", "extras", "ignored",
          "overconfident", "unclear", "inelegant", "accepted", "good"]
WELCOME = {"reproduced", "accepted", "good"}
WORK = ["coding", "review", "research", "design", "writing", "ops", "planning", "other"]
CAUSES = [
    ("safety", r"safeguards flagged|flagged for|usage policy"),
    ("limit", r"rate.?limit|usage limit|limit reached|hit your|\b429\b|quota"),
]
CORRECTION = re.compile(
    r"\b(fuck\w*|wtf|bullshit|retard\w*|stupid|idiot\w*|slop|horrible|disgusting)\b"
    r"|i (did ?n.?t|never) (ask|say|tell|mean|want)|who (the \w+ )?(asked|told)"
    r"|i (said|told you|(literally|explicitly|specifically) )|not what i"
    r"|you (missed|forgot|ignored|assumed)|don.?t assume|answer my"
    r"|^\W*(huh|what)\W*$", re.I)


def model_name(raw):
    """claude-opus-5-6, gpt-6.2-sol and opus-5.6 become opus-5.6, sol-6.2, opus-5.6."""
    name = re.sub(r"^.*/", "", raw or "unknown").lower()
    name = re.sub(r"^(claude|gpt)-", "", name)
    name = re.sub(r"(?<=\d)-(?=\d)", ".", name)
    swapped = re.fullmatch(r"([\d.]+)-([a-z]+)", name)
    return f"{swapped[2]}-{swapped[1]}" if swapped else name


def add(args):
    if len(args.note) > 140:
        sys.exit("error: keep the note under 140 characters")
    if args.count < 1:
        sys.exit("error: --count must be at least 1")
    LOG.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    entry = {"date": datetime.date.today().isoformat(), "model": model_name(args.model),
             "work": args.work, "event": args.event, "count": args.count, "note": args.note}
    with LOG.open("a") as log:
        log.write(json.dumps(entry) + "\n")
    LOG.chmod(0o600)


def collect(since):
    """Everything this machine knows, as plain JSON-ready data."""
    data = {"log": [], "runs": [], "replies": [], "corrections": []}
    if LOG.exists():
        entries = [json.loads(line) for line in LOG.read_text().splitlines() if line.strip()]
        data["log"] = [e for e in entries if e["date"] >= since]
    if not T3.exists():
        return data
    db = sqlite3.connect(f"file:{T3}?mode=ro", uri=True)
    child, title = set(), {}
    for thread, name, payload in db.execute(
            "select thread_id, title, payload_json from orchestration_v2_projection_threads"):
        title[thread] = name
        if (json.loads(payload).get("lineage") or {}).get("relationshipToParent") == "subagent":
            child.add(thread)
    runs, tally = collections.defaultdict(list), collections.Counter()
    for thread, status, asked, payload in db.execute(
            "select thread_id, status, requested_at, payload_json"
            " from orchestration_v2_projection_runs order by requested_at"):
        model = model_name((json.loads(payload).get("modelSelection") or {}).get("model"))
        runs[thread].append((asked[:23], model))
        if thread in child and asked >= since:
            tally[model, failure(db, thread) if status == "failed" else "ok"] += 1
    data["runs"] = [[*key, n] for key, n in tally.items()]
    replies = collections.Counter()
    for thread, sent, payload in db.execute(
            "select thread_id, created_at, payload_json from orchestration_v2_projection_messages"
            " where role = 'user' and created_at >= ?", (since,)):
        message = json.loads(payload)
        # Judge the model that ran before this message, not the one answering it.
        before = [model for asked, model in runs[thread] if asked < sent[:23]]
        if (thread in child or message.get("createdBy") != "user"
                or message.get("scheduledTaskId") or not before):
            continue
        text = message.get("text") or ""
        hit = len(text) < 1200 and bool(CORRECTION.search(text))
        replies[before[-1], hit] += 1
        if hit:
            data["corrections"].append([sent[:10], before[-1], title.get(thread, ""), thread,
                                        " ".join(text.split())[:160]])
    data["replies"] = [[*key, n] for key, n in replies.items()]
    return data


def failure(db, thread):
    for (payload,) in db.execute("select payload_json from orchestration_v2_projection_turn_items"
                                 " where thread_id = ? order by ordinal desc", (thread,)):
        item = json.loads(payload)
        if item.get("type") == "error":
            text = json.dumps(item)
            return next((name for name, words in CAUSES if re.search(words, text, re.I)), "other")
    return "other"


def remote(host, since):
    source = pathlib.Path(__file__).read_text()
    # Send this file over stdin, so the host doesn't need the skill installed.
    done = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", host,
                           f"python3 - dump --since {since}"],
                          input=source, capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise RuntimeError((done.stderr.strip().splitlines() or ["no output"])[-1])
    return json.loads(done.stdout)


def report(args):
    sources, missing = [("this machine", collect(args.since))], []
    for host in args.host:
        try:
            sources.append((host, remote(host, args.since)))
        except (RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
            missing.append(f"{host}: {error}")
    logged, suited, runs, replies = (collections.defaultdict(collections.Counter) for _ in range(4))
    for _, data in sources:
        for entry in data["log"]:
            logged[entry["model"]][entry["event"]] += entry["count"]
            suited[entry["model"], entry.get("work", "other")][entry["event"] in WELCOME] += entry["count"]
        for model, result, n in data["runs"]:
            runs[model][result] += n
        for model, hit, n in data["replies"]:
            replies[model][hit] += n

    print(f"Since {args.since}, from {', '.join(name for name, _ in sources)}")
    print("\nLogged behaviour")
    for model, events in sorted(logged.items()):
        checked = events["reproduced"] + events["not-reproduced"]
        rate = f"  [{events['reproduced']}/{checked} findings reproduced]" if checked else ""
        print(f"  {model:22}" + ", ".join(f"{e} {n}" for e, n in events.most_common()) + rate)
    if not logged:
        print("  nothing yet")
    else:
        print(f"\n{'By kind of work':24}{'work':>10}{'went well':>11}{'problems':>10}")
        for (model, work), n in sorted(suited.items()):
            print(f"  {model:22}{work:>10}{n[True]:11}{n[False]:10}")
    print(f"\n{'Delegated runs':24}{'total':>6}{'failed':>8}{'limit':>7}{'safety':>8}{'other':>7}")
    for model, r in sorted(runs.items(), key=lambda kv: -sum(kv[1].values())):
        total = sum(r.values())
        print(f"  {model:22}{total:6}{total - r['ok']:8}{r['limit']:7}{r['safety']:8}{r['other']:7}")
    print(f"\n{'Replies to a lead model':24}{'total':>6}{'corrections':>13}{'per 100':>9}")
    for model, r in sorted(replies.items(), key=lambda kv: -sum(kv[1].values())):
        total = sum(r.values())
        few = "  too few to judge" if total < 50 else ""
        print(f"  {model:22}{total:6}{r[True]:13}{100 * r[True] / total:9.1f}{few}")
    if args.corrections:
        print("\nCorrections (private)")
        for row in sorted((c for _, d in sources for c in d["corrections"]), reverse=True):
            print("  " + " | ".join(row))
    for problem in missing:
        print(f"\nnot included: {problem}")
    return 1 if missing else 0


def day(text):
    return datetime.date.fromisoformat(text).isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    record = commands.add_parser("add", help="record one behaviour")
    record.add_argument("model")
    record.add_argument("event", choices=EVENTS)
    record.add_argument("--work", choices=WORK, required=True, help="what the model was doing")
    record.add_argument("--note", default="")
    record.add_argument("--count", type=int, default=1)
    month_ago = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    show = commands.add_parser("report", help="summarize this machine and any SSH hosts")
    show.add_argument("--host", action="append", default=[])
    show.add_argument("--corrections", action="store_true")
    dump = commands.add_parser("dump", help="print this machine's data as JSON")
    for command in (show, dump):
        command.add_argument("--since", type=day, default=month_ago)
    args = parser.parse_args()
    if args.command == "add":
        return add(args)
    if args.command == "report":
        return report(args)
    print(json.dumps(collect(args.since)))


if __name__ == "__main__":
    sys.exit(main())
