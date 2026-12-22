"""Dynamic audiences: turn tags into the right member list per platform, then sync only the difference.

Company-keyed platforms (LinkedIn, StackAdapt) take domains. Person-keyed platforms (Google, Meta, Reddit)
take hashed emails, and only from contacts who gave consent.
"""
from __future__ import annotations

import hashlib
from datetime import date

from . import data, tagging
from .actions import Proposal


def hash_email(email: str) -> str:
    return hashlib.sha256(email.strip().lower().encode()).hexdigest()


def qualifies(tags: set[str], spec: dict) -> bool:
    return (all(t in tags for t in spec.get("all", []))
            and (not spec.get("any") or any(t in tags for t in spec["any"])))


def suppressed(tags: set[str], cfg: dict) -> bool:
    return any(t in tags for t in cfg["suppress_tags"])


def plan(spec, cfg, tag_index, accounts, contacts, membership, today: date) -> dict:
    """Return who to add, who to remove, and why. `membership` is what the platform holds today."""
    wanted = {d for d, t in tag_index.items() if qualifies(t, spec) and not suppressed(t, cfg)}
    blocked = {d for d, t in tag_index.items() if suppressed(t, cfg)}
    current = {m["domain"]: data.day(m["last_qualified"]) for m in membership if m["audience_id"] == spec["id"]}

    add = sorted(wanted - current.keys())
    remove, grace = [], []
    for domain in sorted(current.keys() - wanted):
        # Suppression is immediate. Cooling off gets a grace period, so ads don't stop mid-journey.
        if domain in blocked or (today - current[domain]).days >= cfg["exit_grace_days"]:
            remove.append(domain)
        else:
            grace.append(domain)
    final = (current.keys() | set(add)) - set(remove)

    withdrawn = []
    if spec["key"] == "domain":
        reach = sum(int(a["est_reach"]) for a in accounts if a["domain"] in final)
        members = {"add": add, "remove": remove}
    else:
        def emails(domains):
            return sorted(hash_email(c["email"]) for c in contacts
                          if c["domain"] in domains and c["ads_consent"] == "yes")
        reach = len(emails(final))
        # Withdrawn means they were uploaded once. A plain "no" was never sent, so sending it now would leak it.
        withdrawn = sorted(hash_email(c["email"]) for c in contacts
                           if c["domain"] in current and c["ads_consent"] == "withdrawn")
        members = {"add": emails(add), "remove": emails(remove)}
    return {"spec": spec, "add_accounts": add, "remove_accounts": remove, "in_grace": grace,
            "withdrawn": withdrawn, "final_accounts": len(final), "reach": reach, "members": members,
            "churn_pct": 100 * (len(add) + len(remove)) / max(len(current), 1),
            "below_minimum": reach < spec["min_reach"]}


def run(tags: list[dict] | None = None) -> list[dict]:
    cfg, index = data.config("audiences"), tagging.index(tags or tagging.run())
    accounts, contacts, membership = (data.rows(n) for n in ("accounts", "contacts", "audience_membership"))
    return [plan(s, cfg, index, accounts, contacts, membership, data.as_of()) for s in cfg["audience"]]


def proposals(plans: list[dict]) -> list[Proposal]:
    out = []
    for p in plans:
        if p["withdrawn"]:
            s = p["spec"]
            out.append(Proposal(
                agent="audience-builder", type="consent_removal", platform=s["platform"], entity_id=s["id"],
                entity_name=s["name"], before=None, after={"add": [], "remove": p["withdrawn"]},
                reason=f"{len(p['withdrawn'])} contact(s) withdrew consent", evidence={}))
        if not p["add_accounts"] and not p["remove_accounts"]:
            continue
        s = p["spec"]
        out.append(Proposal(
            agent="audience-builder", type="audience_sync", platform=s["platform"], entity_id=s["id"],
            entity_name=s["name"], before=None, after=p["members"],
            reason=f"+{len(p['add_accounts'])} / -{len(p['remove_accounts'])} accounts"
                   + (f"; reach {p['reach']} is under the {s['min_reach']} minimum, so it won't serve yet"
                      if p["below_minimum"] else ""),
            evidence={"add_accounts": p["add_accounts"], "remove_accounts": p["remove_accounts"],
                      "in_grace": p["in_grace"], "reach": p["reach"], "churn_pct": round(p["churn_pct"], 1)}))
    return out
