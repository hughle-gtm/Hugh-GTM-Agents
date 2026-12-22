"""Proposals, policy and the approval queue. Agents never change an ad account directly:

    agent -> proposal -> policy check -> (human approval) -> request rendered -> logged

policy.toml decides which action types are automatic, which wait for a person, and which are blocked.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import data


@dataclass
class Proposal:
    agent: str
    type: str
    platform: str
    entity_id: str
    entity_name: str
    before: object
    after: object
    reason: str
    evidence: dict = field(default_factory=dict)
    created: str = ""
    id: str = ""
    week: str = ""
    status: str = ""       # queued | needs_approval | approved | rejected | blocked | rendered | expired
    policy_note: str = ""
    decided_by: str = ""
    decided_at: str = ""


def now() -> datetime:
    return datetime.now(timezone.utc)


def apply_policy(p: Proposal, policy: dict) -> Proposal:
    p.created = p.created or now().isoformat(timespec="seconds")
    p.week = "{0}-{1}".format(*data.as_of().isocalendar())   # the same ask gets a fresh hearing next week, not tomorrow
    raw = f"{p.week}|{p.type}|{p.platform}|{p.entity_id}|{json.dumps(p.after, sort_keys=True)}"
    p.id = hashlib.sha256(raw.encode()).hexdigest()[:10]
    rule = policy["actions"].get(p.type)
    if rule is None:
        p.status, p.policy_note = "blocked", f"'{p.type}' is not listed in policy.toml"
        return p
    p.status = {"auto": "queued", "approve": "needs_approval", "blocked": "blocked"}[rule["autonomy"]]
    p.policy_note = f"autonomy={rule['autonomy']}"

    if p.type in ("budget_increase", "budget_decrease"):
        change = abs(p.after - p.before) / p.before * 100 if p.before else 100
        if change > rule["max_change_pct"] + 0.01:
            p.status, p.policy_note = "blocked", f"{change:.0f}% change is over the {rule['max_change_pct']}% limit"
        elif p.after > p.before and p.after > policy["global"]["max_daily_budget_per_campaign"]:
            p.status, p.policy_note = "blocked", "over the per-campaign daily budget ceiling"
    if p.type == "audience_sync" and p.status == "queued":
        churn = p.evidence["churn_pct"]
        changed = len(p.evidence["add_accounts"]) + len(p.evidence["remove_accounts"])
        if churn > rule["max_auto_churn_pct"] and changed > rule["small_change_accounts"]:
            p.status = "needs_approval"
            p.policy_note = f"{churn:.0f}% churn is over the {rule['max_auto_churn_pct']}% automatic limit"
    return p


class Queue:
    """A JSON file. Swap for a table or a Slack approval flow; keep the states."""

    def __init__(self, path: Path | None = None):
        self.path = path or data.OUT / "queue.json"
        self.items: dict[str, Proposal] = {}
        if self.path.exists():
            self.items = {d["id"]: Proposal(**d) for d in json.loads(self.path.read_text())}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps([asdict(p) for p in self.items.values()], indent=2) + "\n")

    def submit(self, p: Proposal, policy: dict) -> Proposal:
        p = apply_policy(p, policy)
        existing = self.items.get(p.id)
        # The same ask never re-opens a decision a person already made this week.
        if existing and existing.status in ("approved", "rejected", "rendered"):
            return existing
        # For budgets a no covers the campaign, so asking again with a slightly different amount doesn't work.
        if p.type.startswith("budget_"):
            for q in self.items.values():
                if q.status == "rejected" and (q.week, q.type, q.entity_id) == (p.week, p.type, p.entity_id):
                    return q
        self.items[p.id] = p
        return p

    def decide(self, proposal_id: str, approve: bool, by: str) -> Proposal:
        p = self.items[proposal_id]
        if p.status != "needs_approval":
            raise ValueError(f"{proposal_id} is '{p.status}', not waiting for approval")
        if not by.strip():
            raise ValueError("a decision needs the name of the person who made it")
        p.status, p.decided_by = ("approved" if approve else "rejected"), by
        p.decided_at = now().isoformat(timespec="seconds")
        return p

    def ready(self, policy: dict) -> list[Proposal]:
        """What may go out now. Old proposals expire, because the numbers behind them have moved."""
        if (data.ROOT / policy["global"]["kill_switch_file"]).exists():
            return []
        limit = now() - timedelta(hours=policy["global"]["proposal_expiry_hours"])
        out = []
        for p in self.items.values():
            if p.status in ("queued", "approved"):
                if datetime.fromisoformat(p.created) < limit:
                    p.status = "expired"
                else:
                    out.append(p)
        return out
