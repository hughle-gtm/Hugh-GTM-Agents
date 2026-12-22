"""Search-term triage for Google Search: block waste, promote winners, never block your own demand."""
from __future__ import annotations

from . import data
from .actions import Proposal


def has_phrase(term: str, phrase: str) -> bool:
    """Whole-word match, so 'free' doesn't hit 'freelance'."""
    return f" {phrase} " in f" {term} "


def classify(row: dict, cfg: dict) -> dict:
    term, cost, conv = row["term"].lower(), float(row["cost"]), float(row["conversions"])
    out = {**row, "action": "keep", "match": "", "why": "not enough evidence to act"}
    protected = next((p for p in cfg["protected_phrases"] if has_phrase(term, p)), None)
    wrong_intent = next((p for p in cfg["wrong_intent_phrases"] if has_phrase(term, p)), None)
    if conv >= cfg["promote_min_conversions"] and row["is_keyword"] == "no":
        return out | {"action": "add_keyword", "match": "exact", "why": f"{conv:g} conversions and not yet a keyword"}
    if conv > 0:
        return out | {"why": "converting"}
    if protected:
        return out | {"action": "review" if cost >= cfg["target_cpa"] else "keep",
                      "why": f"contains protected phrase '{protected}'; a person decides"}
    if wrong_intent:
        return out | {"action": "add_negative", "match": "phrase", "phrase": wrong_intent,
                      "why": f"'{wrong_intent}' signals the wrong intent"}
    if cost >= cfg["target_cpa"] * cfg["waste_cpa_multiple"]:
        return out | {"action": "add_negative", "match": "exact",
                      "why": f"${cost:.0f} spent, 0 conversions, target is ${cfg['target_cpa']}"}
    return out


def run() -> list[dict]:
    cfg = data.config("search_terms")
    return protect_winners([classify(r, cfg) for r in data.rows("search_terms")])


def protect_winners(results: list[dict]) -> list[dict]:
    """A phrase negative blocks every search containing it. If one of those converts, a person decides."""
    winners = [r["term"].lower() for r in results if float(r["conversions"]) > 0]
    for r in results:
        hit = next((w for w in winners if r["match"] == "phrase" and has_phrase(w, r["phrase"])), None)
        if hit:
            r |= {"action": "review", "match": "", "why": f"blocking '{r['phrase']}' would also block converting '{hit}'"}
    return results


def proposals(results: list[dict]) -> list[Proposal]:
    out, seen = [], set()
    for r in results:
        if r["action"] not in ("add_negative", "add_keyword"):
            continue
        text = r.get("phrase", r["term"])
        if (r["action"], r["campaign_id"], text) in seen:
            continue
        seen.add((r["action"], r["campaign_id"], text))
        out.append(Proposal(agent="search-term-miner", type=r["action"], platform="google",
                            entity_id=r["campaign_id"], entity_name=r["term"], before=None,
                            after={"text": text, "match": r["match"], "ad_group_id": r["ad_group_id"]},
                            reason=r["why"], evidence={"cost": float(r["cost"]), "clicks": int(r["clicks"]),
                                                       "conversions": float(r["conversions"])}))
    return out
