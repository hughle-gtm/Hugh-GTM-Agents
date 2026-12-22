"""Check AI-written ad copy before a person ever sees it: length, proof, banned claims, duplicates."""
from __future__ import annotations

import re

from . import data


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def lint(variant: dict, cfg: dict, proof: dict, accepted: list[dict]) -> list[str]:
    problems = []
    for name, text in variant["fields"].items():
        limit = cfg["limits"][variant["format"]].get(name)
        if limit is None:
            problems.append(f"{name}: not a field of {variant['format']}")
        elif len(text) > limit:
            problems.append(f"{name}: {len(text)} characters, limit {limit}")
    text = " ".join(variant["fields"].values())
    for phrase in cfg["banned_phrases"]:
        if re.search(rf"\b{re.escape(phrase)}\b", text, re.I):
            problems.append(f"banned phrase: '{phrase}'")

    # Any number in an ad is a claim. It has to come from the approved proof it cites.
    claim = proof.get(variant.get("proof_id", ""))
    numbers = set(re.findall(r"\d+(?:\.\d+)?", text))
    if variant.get("proof_id") and claim is None:
        problems.append(f"proof_id '{variant['proof_id']}' is not in the proof library")
    unsupported = numbers - set(re.findall(r"\d+(?:\.\d+)?", claim["claim"] if claim else ""))
    if unsupported:
        problems.append(f"number not in cited proof: {', '.join(sorted(unsupported))}")
    if claim and not claim["approved"]:
        problems.append(f"proof '{variant['proof_id']}' is not approved for ads")

    mine = words(text)
    for other in accepted:
        if other["format"] == variant["format"]:
            theirs = words(" ".join(other["fields"].values()))
            if len(mine & theirs) / len(mine | theirs) > cfg["max_similarity"]:
                problems.append(f"too similar to {other['id']}")
    return problems


def run(variants: list[dict] | None = None) -> list[dict]:
    cfg = data.config("creative")["lint"]
    proof = {p["id"]: p for p in data.load_json("proof_library")}
    accepted, results = [], []
    for v in data.load_json("creative_variants") if variants is None else variants:
        problems = lint(v, cfg, proof, accepted)
        if not problems:
            accepted.append(v)
        results.append({"id": v["id"], "format": v["format"], "status": "fail" if problems else "pass",
                        "problems": problems})
    return results
