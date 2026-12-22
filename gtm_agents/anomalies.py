"""Anomaly checks: yesterday against the last four weeks, plus a separate test for broken tracking."""
from __future__ import annotations

import math
from datetime import date, timedelta
from statistics import median

from . import data


def robust_z(value: float, history: list[float]) -> float:
    """Median and MAD instead of mean and standard deviation, so one odd day doesn't hide the next."""
    mid = median(history)
    spread = 1.4826 * median(abs(h - mid) for h in history)
    return (value - mid) / max(spread, 0.05 * abs(mid), 1e-9)


def assess(campaign: dict, perf: list[dict], cfg: dict, today: date) -> list[dict]:
    yesterday = today - timedelta(days=1)
    mine = sorted((r for r in perf if r["campaign_id"] == campaign["campaign_id"]
                   and data.day(r["date"]) <= yesterday), key=lambda r: r["date"])[-(cfg["history_days"] + 1):]
    found = []

    def add(kind, severity, detail):
        found.append({"campaign_id": campaign["campaign_id"], "name": campaign["name"],
                      "platform": campaign["platform"], "kind": kind, "severity": severity, "detail": detail})

    if not mine or data.day(mine[-1]["date"]) < yesterday:
        add("no_data", "high", f"no numbers for {yesterday}. The import may have failed, so nothing else was checked")
        return found
    if len(mine) <= cfg["min_history_days"]:
        return []
    *history, last = mine
    metrics = {"spend": lambda r: float(r["spend"]),
               "cpc": lambda r: float(r["spend"]) / max(int(r["clicks"]), 1),
               "ctr": lambda r: int(r["clicks"]) / max(int(r["impressions"]), 1)}
    if float(last["spend"]) == 0:
        add("not_serving", "high", "spent $0 yesterday. Check billing, disapprovals and end dates")
    else:
        for name, fn in metrics.items():
            past = [fn(r) for r in history]
            z, change = robust_z(fn(last), past), fn(last) / median(past) - 1 if median(past) else 0
            if abs(z) >= cfg["z_threshold"] and abs(change) * 100 >= cfg["min_change_pct"]:
                add(name, "high" if name == "spend" and change > 0 else "medium",
                    f"{name} {change:+.0%} against its {len(past)}-day median (z {z:+.1f})")

    # Tracking break: clicks carry on, conversions stop. Ask how likely zero is at the normal rate.
    n = cfg["tracking_window_days"]
    recent, before = mine[-n:], mine[:-n]
    clicks_before = sum(int(r["clicks"]) for r in before)
    rate = sum(float(r["conversions"]) for r in before) / clicks_before if clicks_before else 0
    expected = rate * sum(int(r["clicks"]) for r in recent)
    if sum(float(r["conversions"]) for r in recent) == 0 and expected >= cfg["tracking_min_expected"]:
        add("tracking_break", "critical", f"0 conversions in {n} days, {expected:.1f} expected "
                                          f"(chance {math.exp(-expected):.1%}). Check the tag before touching budget")
    return found


def run() -> list[dict]:
    cfg, perf = data.config("anomalies"), data.rows("daily_performance")
    order = {"critical": 0, "high": 1, "medium": 2}
    found = [a for c in data.rows("campaigns") if c["status"] == "active"
             for a in assess(c, perf, cfg, data.as_of())]
    return sorted(found, key=lambda a: (order[a["severity"]], a["campaign_id"]))
