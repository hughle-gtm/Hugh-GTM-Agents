"""Pipeline report: spend joined to opportunities through resolved accounts, with the rules written down.

  sourced     the platform had the account's LAST paid visit in the lookback before the opportunity opened
  influenced  the account had ANY paid visit from the platform in that lookback. Platforms overlap, so
              influenced pipeline must never be added up across platforms
"""
from __future__ import annotations

from collections import defaultdict
from datetime import timedelta

from . import data, identity


def pipeline(resolved: list[dict], opps: list[dict], lookback_days: int) -> dict[str, dict]:
    touches = defaultdict(list)
    for e in resolved:
        if e["domain"] and e["utm_medium"] in ("cpc", "paid_social", "programmatic"):
            touches[e["domain"]].append((e["ts"], e["utm_source"]))
    out = defaultdict(lambda: {"sourced": 0, "sourced_opps": 0, "influenced": 0, "influenced_opps": 0})
    for o in opps:
        if o["qualified"] != "yes":
            continue
        opened = data.day(o["created"])
        window = sorted(t for t in touches[o["domain"]]
                        if opened - timedelta(days=lookback_days) <= data.day(t[0]) < opened)
        if not window:
            continue
        out[window[-1][1]]["sourced"] += round(float(o["amount"]))
        out[window[-1][1]]["sourced_opps"] += 1
        for platform in {p for _, p in window}:
            out[platform]["influenced"] += round(float(o["amount"]))
            out[platform]["influenced_opps"] += 1
    return dict(out)


def run(resolved: list[dict] | None = None) -> list[dict]:
    cfg, today = data.config("business"), data.as_of()
    start = today - timedelta(days=cfg["report_window_days"])
    opps = [o for o in data.rows("opportunities") if start <= data.day(o["created"]) < today]
    pipe = pipeline(resolved or identity.run(), opps, cfg["attribution_lookback_days"])
    spend = defaultdict(float)
    for r in data.rows("daily_performance"):
        if start <= data.day(r["date"]) < today:
            spend[r["platform"]] += float(r["spend"])
    empty = {"sourced": 0, "sourced_opps": 0, "influenced": 0, "influenced_opps": 0}
    return [{"platform": p, "spend": round(s), **pipe.get(p, empty),
             "pipeline_per_dollar": round(pipe.get(p, empty)["sourced"] / s, 1) if s else 0}
            for p, s in sorted(spend.items(), key=lambda x: -x[1])]
