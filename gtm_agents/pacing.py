"""Budget pacing: project month-end spend and propose small, capped daily-budget moves."""
from __future__ import annotations

import calendar
from datetime import date, timedelta

from . import anomalies, data
from .actions import Proposal


def assess(campaign: dict, perf: list[dict], cfg: dict, today: date) -> dict:
    """`today` is a partial day, so all maths uses complete days up to yesterday."""
    yesterday = today - timedelta(days=1)
    mine = [r for r in perf if r["campaign_id"] == campaign["campaign_id"] and data.day(r["date"]) <= yesterday]
    month = [r for r in mine if data.day(r["date"]).replace(day=1) == today.replace(day=1)]
    recent = [r for r in mine if data.day(r["date"]) > yesterday - timedelta(days=7)]
    lookback = [r for r in mine if data.day(r["date"]) > yesterday - timedelta(days=cfg["efficiency_window_days"])]

    budget, daily = float(campaign["monthly_budget"]), float(campaign["daily_budget"])
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    days_left = days_in_month - today.day + 1
    mtd = sum(float(r["spend"]) for r in month)
    run_rate = sum(float(r["spend"]) for r in recent) / 7
    projected = mtd + run_rate * days_left
    pace = projected / budget
    spend, conv = sum(float(r["spend"]) for r in lookback), sum(float(r["conversions"]) for r in lookback)
    cpa = spend / conv if conv else None
    target = float(campaign["target_cpa"])
    ideal_daily = max(budget - mtd, 0) / days_left
    utilisation = run_rate / daily

    result = {"campaign_id": campaign["campaign_id"], "name": campaign["name"], "platform": campaign["platform"],
              "mtd": round(mtd), "budget": round(budget), "projected": round(projected), "pace_pct": round(pace * 100),
              "cpa": round(cpa) if cpa else None, "target_cpa": round(target), "daily_budget": daily,
              "proposed_daily": daily}

    def verdict(status, why, proposed=daily):
        return {**result, "status": status, "why": why, "proposed_daily": round(proposed, 2)}

    if abs(pace - 1) <= cfg["tolerance_pct"] / 100:
        return verdict("on_pace", "projected spend is within tolerance")
    if (today - data.day(campaign["last_budget_change"])).days < cfg["cooldown_days"]:
        return verdict("cooldown", f"budget changed {campaign['last_budget_change']}; let it settle first")
    step = cfg["max_step_pct"] / 100
    if pace > 1:
        return verdict("decrease", f"on track to spend {pace:.0%} of budget", max(ideal_daily, daily * (1 - step)))
    if utilisation < cfg["min_utilisation"]:
        return verdict("constrained", f"spends only {utilisation:.0%} of its daily budget; more budget won't help. "
                                      "Check bids, audience size and disapprovals")
    if cpa is None or cpa > target * cfg["max_cpa_ratio_to_scale"]:
        shown = f"${cpa:.0f}" if cpa else "none recorded"
        return verdict("hold", f"underpacing, but cost per conversion ({shown}) is over the ${target:.0f} target. "
                               "Move the money instead of forcing it")
    return verdict("increase", f"on track to spend {pace:.0%} of budget with cost per conversion under target",
                   min(ideal_daily, daily * (1 + step)))


def run() -> list[dict]:
    cfg, perf = data.config("pacing"), data.rows("daily_performance")
    # A campaign with a serious open alert has numbers you can't trust yet: no budget moves on it.
    alerts = {a["campaign_id"]: a["kind"] for a in anomalies.run() if a["severity"] in ("critical", "high")}
    results = [assess(c, perf, cfg, data.as_of()) for c in data.rows("campaigns") if c["status"] == "active"]
    for r in results:
        if r["campaign_id"] in alerts:
            r |= {"status": "frozen", "proposed_daily": r["daily_budget"],
                  "why": f"open {alerts[r['campaign_id']]} alert; fix that before any budget change"}
    return results


def proposals(results: list[dict]) -> list[Proposal]:
    return [Proposal(agent="budget-pacer", type=f"budget_{r['status']}", platform=r["platform"],
                     entity_id=r["campaign_id"], entity_name=r["name"], before=r["daily_budget"],
                     after=r["proposed_daily"], reason=r["why"],
                     evidence={k: r[k] for k in ("mtd", "budget", "projected", "pace_pct", "cpa", "target_cpa")})
            for r in results if r["status"] in ("increase", "decrease") and r["proposed_daily"] != r["daily_budget"]]
