"""ABM account scoring: fit + engagement + intent, with decay, dedupe and an explanation per account.

The same maths is in warehouse/03_scoring.sql, and tests/test_warehouse.py proves the two agree.
"""
from __future__ import annotations

import math
from collections import defaultdict
from datetime import date

from . import data, identity


def fit_score(account: dict, cfg: dict) -> int:
    fit = cfg["fit"]
    if account["industry"] in fit["disqualified_industries"]:
        return 0
    score = 0
    score += fit["industry_points"] if account["industry"] in fit["icp_industries"] else 0
    score += fit["size_points"] if fit["employees_min"] <= int(account["employees"]) <= fit["employees_max"] else 0
    score += fit["tech_points"] if set(account["tech"].split("|")) & set(fit["icp_tech"]) else 0
    score += fit["region_points"] if account["region"] in fit["icp_regions"] else 0
    return score


def decay(age_days: int, half_life: float) -> float:
    return 0.5 ** (age_days / half_life)


def engagement(events: list[dict], cfg: dict, today: date) -> dict[str, dict]:
    """One person doing one thing ten times in a day counts once, so a refresh habit can't make an MQA."""
    signals, eng = cfg["signals"], cfg["engagement"]
    seen = set()
    by_signal: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    people: dict[str, set] = defaultdict(set)
    for e in events:
        when = data.day(e["ts"])
        age = (today - when).days
        if not e["domain"] or e["event"] not in signals or not 0 <= age <= eng["window_days"]:
            continue
        key = (e["domain"], e["person"], e["event"], when)
        if key in seen:
            continue
        seen.add(key)
        s = signals[e["event"]]
        by_signal[e["domain"]][e["event"]] += s["weight"] * decay(age, s["half_life_days"])
        people[e["domain"]].add(e["person"])

    result = {}
    for domain, parts in by_signal.items():
        n = len(people[domain])
        breadth = 1 + eng["breadth_bonus_per_person"] * min(n - 1, eng["breadth_max_extra_people"])
        raw = sum(parts.values()) * breadth
        result[domain] = {
            "score": 100 * (1 - math.exp(-raw / eng["saturation"])),
            "people": n,
            "top_signals": sorted(parts, key=parts.get, reverse=True)[:3],
        }
    return result


def intent(records: list[dict], cfg: dict, today: date) -> dict[str, tuple[float, str]]:
    best: dict[str, tuple[float, str]] = {}
    for r in records:
        age = (today - data.day(r["week"])).days
        if age < 0 or r["topic"] not in cfg["intent"]["topics"]:
            continue
        value = float(r["score"]) * decay(age, cfg["intent"]["half_life_days"])
        if value > best.get(r["domain"], (0.0, ""))[0]:
            best[r["domain"]] = (value, r["topic"])
    return best


def stage(row: dict, account: dict, open_opps: set[str], cfg: dict) -> str:
    s = cfg["stages"]
    if account["crm_status"] == "customer":
        return "customer"
    if account["domain"] in open_opps:
        return "opportunity"
    if row["fit"] == 0:
        return "disqualified"
    qualifies = (row["total"] >= s["mqa_total"] and row["engagement"] >= s["mqa_engagement"]
                 and row["people"] >= s["mqa_people"])
    # Hysteresis: an MQA stays one until it clearly cools, so accounts don't flap in and out of plays.
    if qualifies or (account["prev_stage"] == "mqa" and row["total"] >= s["mqa_exit_total"]):
        return "mqa"
    if row["engagement"] >= s["engaged_engagement"]:
        return "engaged"
    return "aware" if row["engagement"] >= s["aware_engagement"] else "unaware"


def score(accounts, events, intent_rows, opps, cfg, today) -> list[dict]:
    eng, topic = engagement(events, cfg, today), intent(intent_rows, cfg, today)
    open_opps = {o["domain"] for o in opps if o["status"] == "open"}
    w, scored = cfg["weights"], []
    for a in accounts:
        e = eng.get(a["domain"], {"score": 0.0, "people": 0, "top_signals": []})
        i, i_topic = topic.get(a["domain"], (0.0, ""))
        fit = fit_score(a, cfg)
        row = {
            "domain": a["domain"], "name": a["name"], "fit": fit,
            "engagement": round(e["score"], 1), "intent": round(i, 1), "people": e["people"],
            "total": round(0.0 if fit == 0 else w["fit"] * fit + w["engagement"] * e["score"] + w["intent"] * i, 1),
        }
        row["stage"] = stage(row, a, open_opps, cfg)
        row["prev_stage"] = a["prev_stage"]
        row["intent_topic"] = i_topic
        row["why"] = (f"fit {fit}, {e['people']} people, top signals: {', '.join(e['top_signals']) or 'none'}"
                      + (f"; intent on {i_topic}" if i_topic else ""))
        scored.append(row)
    return sorted(scored, key=lambda r: (-r["total"], r["domain"]))


def run(resolved: list[dict] | None = None) -> list[dict]:
    return score(data.rows("accounts"), resolved if resolved is not None else identity.run(),
                 data.rows("intent"), data.rows("opportunities"), data.config("scoring"), data.as_of())
