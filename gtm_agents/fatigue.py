"""Creative fatigue: is this ad's click-through rate really falling, or is it noise?"""
from __future__ import annotations

import math
from datetime import date, timedelta

from . import data
from .actions import Proposal


def window(rows: list[dict], start: date, end: date) -> tuple[int, int]:
    picked = [r for r in rows if start <= data.day(r["date"]) <= end]
    return sum(int(r["impressions"]) for r in picked), sum(int(r["clicks"]) for r in picked)


def z_score(imp_a: int, clk_a: int, imp_b: int, clk_b: int) -> float:
    """Two-proportion z. Positive means A (earlier) had the higher click-through rate."""
    pooled = (clk_a + clk_b) / (imp_a + imp_b)
    se = math.sqrt(pooled * (1 - pooled) * (1 / imp_a + 1 / imp_b))
    return (clk_a / imp_a - clk_b / imp_b) / se if se else 0.0


def assess(creative: dict, rows: list[dict], cfg: dict, today: date) -> dict:
    mine = [r for r in rows if r["creative_id"] == creative["creative_id"]]
    end, launched = today - timedelta(days=1), data.day(creative["launched"])
    size = timedelta(days=cfg["window_days"] - 1)
    result = {**{k: creative[k] for k in ("creative_id", "campaign_id", "platform", "headline", "angle")},
              "frequency_7d": float(creative["frequency_7d"]), "drop_pct": 0, "z": 0.0}
    if (end - launched).days + 1 < cfg["window_days"] * 2:
        return {**result, "status": "too_new", "why": "needs two full windows of data"}
    early = window(mine, launched, launched + size)
    recent = window(mine, end - size, end)
    if min(early[0], recent[0]) < cfg["min_impressions"]:
        return {**result, "status": "not_enough_data", "why": f"fewer than {cfg['min_impressions']} impressions"}

    drop = 1 - (recent[1] / recent[0]) / (early[1] / early[0]) if early[1] else 0.0
    z = z_score(*early, *recent)
    result |= {"drop_pct": round(drop * 100), "z": round(z, 1)}
    tired = drop * 100 >= cfg["refresh_drop_pct"] and z >= cfg["min_z"]
    saturated = result["frequency_7d"] >= cfg["max_frequency_7d"].get(creative["platform"], math.inf)
    why = f"CTR {early[1]/early[0]:.2%} at launch, {recent[1]/recent[0]:.2%} now; frequency {result['frequency_7d']}"
    if tired:
        return {**result, "status": "refresh", "why": why}
    if saturated:
        return {**result, "status": "watch", "why": why + " (high; widen the audience before replacing the ad)"}
    return {**result, "status": "healthy", "why": why}


def run() -> list[dict]:
    cfg, rows = data.config("creative")["fatigue"], data.rows("creative_performance")
    return [assess(c, rows, cfg, data.as_of()) for c in data.rows("creatives")]


def proposals(results: list[dict]) -> list[Proposal]:
    """Refresh means: brief new variants now, and pause the old ad only once a replacement is live."""
    return [Proposal(agent="creative-producer", type="creative_refresh_brief", platform=r["platform"],
                     entity_id=r["creative_id"], entity_name=r["headline"], before="live", after="brief replacement",
                     reason=r["why"], evidence={"drop_pct": r["drop_pct"], "z": r["z"], "retired_angle": r["angle"]})
            for r in results if r["status"] == "refresh"]
