"""Command line. `python -m gtm_agents demo` runs the whole system on the sample data."""
from __future__ import annotations

import argparse
import json
import sys

from . import (actions, adapters, anomalies, audiences, creative_lint, data, fatigue, identity, launch_qa,
               pacing, report, scoring, search_terms, tagging)


def table(rows: list[dict], columns: list[str]) -> str:
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    lines += ["| " + " | ".join(str(r[c]) if r[c] is not None else "-" for c in columns) + " |" for r in rows]
    return "\n".join(lines)


def cmd_resolve(_):
    resolved = identity.run()
    data.write_csv("resolved_events", resolved)
    for method, n in identity.coverage(resolved).items():
        print(f"{method:16} {n:5}  {n / len(resolved):.0%}")
    unresolved = identity.coverage(resolved).get("unresolved", 0)
    print(f"\n{1 - unresolved / len(resolved):.0%} of {len(resolved)} events tied to a company")


def cmd_score(_):
    scores = scoring.run()
    data.write_csv("account_scores", scores)
    print(table(scores[:15], ["domain", "fit", "engagement", "intent", "people", "total", "stage", "why"]))
    print("\nStage changes since the last run (prev_stage in accounts.csv):")
    for s in scores:
        if s["stage"] != s["prev_stage"]:
            print(f"- {s['name']}: {s['prev_stage']} to {s['stage']}")
    print(f"\nAll accounts: {data.OUT / 'account_scores.csv'}")


def cmd_tag(_):
    tags = tagging.run()
    data.write_csv("account_tags", tags)
    print("\n".join(f"{d}: {' '.join(sorted(t))}" for d, t in sorted(tagging.index(tags).items())))


def cmd_audiences(_):
    plans = audiences.run()
    rows = [{"audience": p["spec"]["id"], "add": len(p["add_accounts"]), "remove": len(p["remove_accounts"]),
             "in_grace": len(p["in_grace"]), "accounts": p["final_accounts"], "reach": p["reach"],
             "serves": "no, under minimum" if p["below_minimum"] else "yes"} for p in plans]
    print(table(rows, list(rows[0])))
    tags = tagging.index(tagging.run())
    for p in plans:
        print(f"\n{p['spec']['id']}")
        for label, key in (("add", "add_accounts"), ("remove", "remove_accounts"), ("in grace", "in_grace")):
            for d in p[key]:
                print(f"  {label:8} {d}: {' '.join(sorted(tags.get(d, [])))}")
        if p["withdrawn"]:
            print(f"  consent withdrawn: {len(p['withdrawn'])} contact(s) to remove")


def cmd_pacing(_):
    print(table(pacing.run(), ["name", "mtd", "projected", "budget", "pace_pct", "cpa", "target_cpa", "daily_budget", "proposed_daily",
                               "status", "why"]))


def cmd_fatigue(_):
    print(table(fatigue.run(), ["creative_id", "platform", "drop_pct", "z", "frequency_7d", "status", "why"]))


def load_file(path):
    try:
        with open(path, encoding="utf-8") as f:
            content = json.load(f)
    except (OSError, json.JSONDecodeError) as err:
        sys.exit(f"Can't read {path}: {err}")
    return [content] if isinstance(content, dict) else content


def cmd_lint(args):
    results = creative_lint.run(load_file(args.file) if args.file else None)
    for r in results:
        print(f"{r['status'].upper():5} {r['id']} ({r['format']})" + "".join(f"\n      - {p}" for p in r["problems"]))
    return 1 if args.file and any(r["status"] == "fail" for r in results) else 0


def cmd_qa(args):
    results = launch_qa.run(load_file(args.file) if args.file else None)
    for r in results:
        print(f"{r['status'].upper():8} {r['name']}")
        print("".join(f"      [{i['severity']}] {i['rule']}: {i['detail']}\n" for i in r["issues"]), end="")
    return 1 if args.file and any(r["status"] == "blocked" for r in results) else 0


def cmd_anomalies(_):
    print(table(anomalies.run(), ["severity", "platform", "name", "kind", "detail"]))


def cmd_search_terms(_):
    print(table(search_terms.run(), ["term", "cost", "conversions", "action", "match", "why"]))


def cmd_report(_):
    print(table(report.run(), ["platform", "spend", "sourced_opps", "sourced", "influenced_opps", "influenced",
                               "pipeline_per_dollar"]))


def cmd_propose(args):
    """Put changes in the queue: every agent's, or one agent's with --only."""
    policy, queue = data.config("policy"), actions.Queue()
    makers = {"budget-pacer": lambda: pacing.proposals(pacing.run()),
              "audience-builder": lambda: audiences.proposals(audiences.run()),
              "creative-producer": lambda: fatigue.proposals(fatigue.run()),
              "search-term-miner": lambda: search_terms.proposals(search_terms.run())}
    found = [p for name, make in makers.items() if args.only in (None, name) for p in make()]
    submitted = [queue.submit(p, policy) for p in found]
    queue.save()
    print(table([vars(p) for p in submitted], ["id", "status", "agent", "platform", "type", "entity_name", "reason"]))
    return submitted


def cmd_decide(args):
    if not sys.stdin.isatty():
        sys.exit("Approvals need a person at a terminal. Agents: show the proposal and ask, don't approve it yourself.")
    queue = actions.Queue()
    p = queue.items.get(args.id) or sys.exit(f"No proposal {args.id}")
    print(json.dumps(vars(p), indent=2))
    if input(f"Type {args.command} to confirm: ").strip() != args.command:
        sys.exit("Nothing changed.")
    try:
        queue.decide(args.id, args.command == "approve", args.by)
    except ValueError as err:
        sys.exit(str(err))
    queue.save()


def cmd_render(_):
    queue = actions.Queue()
    ready = queue.ready(data.config("policy"))
    requests = []
    for p in ready:
        requests += [{"proposal": p.id, **r} for r in adapters.render(p)]
        p.status = "rendered"
    queue.save()
    data.OUT.mkdir(parents=True, exist_ok=True)
    (data.OUT / "requests.json").write_text(json.dumps(requests, indent=2) + "\n")
    print(f"{len(ready)} proposals became {len(requests)} requests in {data.OUT / 'requests.json'}. Nothing was sent.")


def change(p) -> str:
    if p.type.startswith("budget_"):
        return f"${p.before:.0f} to ${p.after:.0f} a day"
    return f"add '{p.after['text']}' ({p.after['match']})" if p.type == "add_keyword" else "see reason"


def daily_brief(submitted) -> str:
    resolved = identity.run()
    scores = scoring.run(resolved)
    alerts, waiting = anomalies.run(), [p for p in submitted if p.status == "needs_approval"]
    movers = [s for s in scores if s["stage"] == "mqa" and s["prev_stage"] != "mqa"]
    known = len(resolved) - identity.coverage(resolved).get("unresolved", 0)
    waiting_rows = [{**vars(p), "change": change(p)} for p in waiting]
    return "\n\n".join([
        f"# Daily brief, {data.as_of()}",
        "_Sample data for Lanternbase, a made-up incident-response software company._",
        f"**{len(alerts)} alerts, {len(waiting)} decisions waiting, {len(movers)} accounts newly sales-ready.** "
        f"{known / len(resolved):.0%} of web events were tied to a company.",
        "## Fix first", table(alerts, ["severity", "platform", "name", "kind", "detail"]),
        "## Needs your decision",
        table(waiting_rows, ["id", "type", "platform", "entity_name", "change", "reason", "policy_note"]),
        "## Worth a look (no change proposed)",
        "\n".join([f"- {r['name']}: {r['status']}. {r['why']}" for r in pacing.run()
                   if r["status"] in ("hold", "constrained", "frozen")]
                  + [f"- Search term \"{t['term']}\" (${t['cost']}): {t['why']}" for t in search_terms.run()
                     if t["action"] == "review"]),
        "## Accounts for Sales today", table(movers, ["name", "total", "people", "why"]),
        "## Cleared by policy (nothing has been sent)",
        "\n".join(f"- {p.agent}: {p.type} on {p.platform}, {p.entity_name}: {p.reason}"
                  for p in submitted if p.status in ("queued", "rendered")),
        "## Spend and pipeline",
        table(report.run(resolved), ["platform", "spend", "sourced_opps", "sourced", "influenced", "pipeline_per_dollar"]),
        "Sourced gives each opportunity to one platform (last paid visit), so it can be added up. "
        "Influenced overlaps between platforms, so it can't.",
    ]) + "\n"


def cmd_demo(args):
    for title, fn in (("1. De-anonymize web visits", cmd_resolve), ("2. Score accounts", cmd_score),
                      ("3. Tag accounts", cmd_tag), ("4. Plan audience syncs", cmd_audiences),
                      ("5. Check anomalies", cmd_anomalies), ("6. Check pacing", cmd_pacing),
                      ("7. Check creative fatigue", cmd_fatigue), ("8. Lint AI-written copy", cmd_lint),
                      ("9. QA launch drafts", cmd_qa), ("10. Triage search terms", cmd_search_terms)):
        print(f"\n## {title}\n")
        fn(args)
    print("\n## 11. Submit proposals\n")
    submitted = cmd_propose(args)
    brief = data.OUT / "daily_brief.md"
    brief.write_text(daily_brief(submitted), encoding="utf-8")
    print("\n## 12. Render what policy allows\n")
    cmd_render(args)
    print(f"\nDaily brief: {brief}")


def main() -> int:
    parser = argparse.ArgumentParser(prog="gtm_agents", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {"demo": cmd_demo, "resolve": cmd_resolve, "score": cmd_score, "tag": cmd_tag,
                "audiences": cmd_audiences, "pacing": cmd_pacing, "fatigue": cmd_fatigue, "lint": cmd_lint,
                "qa": cmd_qa, "anomalies": cmd_anomalies, "search-terms": cmd_search_terms, "report": cmd_report,
                "propose": cmd_propose, "render": cmd_render, "approve": cmd_decide, "reject": cmd_decide}
    for name in commands:
        p = sub.add_parser(name)
        if name in ("lint", "qa"):
            p.add_argument("file", nargs="?", help="JSON file to check; defaults to the sample")
        if name in ("propose", "demo"):
            p.add_argument("--only", choices=["budget-pacer", "audience-builder", "creative-producer",
                                              "search-term-miner"], help=argparse.SUPPRESS if name == "demo" else
                           "queue one agent's changes instead of everyone's")
        if name in ("approve", "reject"):
            p.add_argument("id")
            p.add_argument("--by", required=True, help="name of the person deciding")
        p.set_defaults(fn=commands[name], **({"file": None} if name == "demo" else {}))
    args = parser.parse_args()
    result = args.fn(args)
    return result if isinstance(result, int) else 0


if __name__ == "__main__":
    sys.exit(main())
