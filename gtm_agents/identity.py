"""De-anonymization: resolve each web event to a company, or admit that we can't.

Waterfall, strongest evidence first:
  1. known_person     the visitor gave us a work email at some point (first-party, stitched backwards)
  2. provider_agree   two IP-to-company providers name the same company
  3. single_provider  one provider only, at or above the confidence floor
  -  unresolved       conflict, low confidence, ISP / hosting / VPN traffic, or no data

Everything here resolves to a COMPANY. It never guesses who an anonymous person is.
"""
from __future__ import annotations

from collections import defaultdict

from . import data


def canonical_domains(accounts: list[dict]) -> dict[str, str]:
    """Map every alias (subsidiary, regional domain) to the account's primary domain."""
    mapping = {}
    for a in accounts:
        mapping[a["domain"]] = a["domain"]
        for alias in filter(None, a["alias_domains"].split("|")):
            mapping[alias] = a["domain"]
    return mapping


def resolve(events: list[dict], lookups: list[dict], accounts: list[dict], cfg: dict) -> list[dict]:
    canon = canonical_domains(accounts)
    ignored = set(cfg["free_email_domains"]) | set(cfg["own_domains"])

    # 1. Latest work-email domain per visitor. This reaches back over their earlier anonymous events.
    known: dict[str, tuple[str, str]] = {}
    for e in sorted(events, key=lambda e: e["ts"]):
        if "@" in e["email"]:
            domain = e["email"].rsplit("@", 1)[1].strip().lower()
            if domain not in ignored:
                known[e["visitor_id"]] = (canon.get(domain, domain), e["email"].strip().lower())

    # 2. Provider answers per IP. Residential and hosting IPs say nothing about an employer.
    by_ip: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for r in lookups:
        if r["ip_type"] == "business" and r["domain"] not in ignored:
            by_ip[r["ip"]].append((canon.get(r["domain"], r["domain"]), float(r["confidence"])))

    resolved = []
    for e in events:
        domain, method, confidence, person = "", "unresolved", 0.0, e["visitor_id"]
        answers = by_ip.get(e["ip"], [])
        names = {d for d, _ in answers}
        best = max((c for _, c in answers), default=0.0)
        if e["visitor_id"] in known:
            domain, person = known[e["visitor_id"]]
            method, confidence = "known_person", 1.0
        elif len(answers) >= 2 and len(names) == 1:
            domain, method, confidence = names.pop(), "provider_agree", best
        elif len(answers) == 1 and best >= cfg["single_provider_min_confidence"]:
            domain, method, confidence = names.pop(), "single_provider", best
        resolved.append({**e, "domain": domain, "person": person, "method": method, "confidence": confidence})
    return resolved


def run() -> list[dict]:
    return resolve(data.rows("events"), data.rows("ip_lookups"), data.rows("accounts"), data.config("identity"))


def coverage(resolved: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = defaultdict(int)
    for r in resolved:
        counts[r["method"]] += 1
    return dict(sorted(counts.items()))
