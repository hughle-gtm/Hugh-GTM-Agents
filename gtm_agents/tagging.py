"""ABM tagging: turn scores and firmographics into namespaced tags that every platform and report shares.

A tag is `namespace:value`. In exclusive namespaces (tier, seg, stage, play) an account holds one value:
the first matching rule in config/tags.toml wins. Every tag records the rule that set it.
"""
from __future__ import annotations

from . import data, scoring

OPS = {
    "eq": lambda have, want: str(have) == str(want),
    "in": lambda have, want: str(have) in want,
    "gte": lambda have, want: float(have) >= want,
    "lt": lambda have, want: float(have) < want,
    "has": lambda have, want: want in str(have).split("|"),
}


def matches(record: dict, when: dict) -> bool:
    """`when` keys are field__op, e.g. {"employees__gte": 1000, "stage__in": ["mqa"]}. All must hold."""
    for key, want in when.items():
        field, op = key.rsplit("__", 1)
        if not OPS[op](record[field], want):
            return False
    return True


def tag_accounts(accounts: list[dict], scores: list[dict], cfg: dict) -> list[dict]:
    by_domain = {s["domain"]: s for s in scores}
    tags = []
    for a in accounts:
        record = {**a, **by_domain[a["domain"]]}
        held = {}
        for rule in cfg["rule"]:
            namespace = rule["tag"].split(":")[0]
            if namespace in held and namespace in cfg["exclusive_namespaces"]:
                continue
            if matches(record, rule["when"]):
                held[namespace] = rule["tag"]
                tags.append({"domain": a["domain"], "tag": rule["tag"], "rule": rule["id"]})
        tags.append({"domain": a["domain"], "tag": f"stage:{record['stage']}", "rule": "scoring"})
        if record["intent_topic"] and record["intent"] >= cfg["intent_tag_min_score"]:
            tags.append({"domain": a["domain"], "tag": f"intent:{record['intent_topic']}", "rule": "scoring"})
    return tags


def index(tags: list[dict]) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for t in tags:
        out.setdefault(t["domain"], set()).add(t["tag"])
    return out


def run(scores: list[dict] | None = None) -> list[dict]:
    return tag_accounts(data.rows("accounts"), scores or scoring.run(), data.config("tags"))
