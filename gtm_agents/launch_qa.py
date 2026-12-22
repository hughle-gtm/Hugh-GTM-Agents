"""Pre-launch QA. A blocker stops the launch; a warning needs a person to say it's intended."""
from __future__ import annotations

from urllib.parse import parse_qs, urlparse

from . import data


def malformed(c: dict, cfg: dict) -> list[dict]:
    """Problems that would make the other checks meaningless: missing fields, wrong types, unknown platform."""
    kinds = {"name": str, "platform": str, "ads": list, "exclusions": list, "locations": list, "daily_budget": (int, float),
             "conversion_goal": str, "starting_status": str}
    bad = [f"{k} is missing or not the right type" for k, kind in kinds.items() if not isinstance(c.get(k), kind)]
    if isinstance(c.get("platform"), str) and c["platform"] not in cfg["platform_codes"]:
        bad.append(f"unknown platform '{c['platform']}'; use one of {', '.join(cfg['platform_codes'])}")
    bad += ["every ad needs an id and a url" for ad in c.get("ads") or [] if not (ad.get("id") and ad.get("url"))][:1]
    return [{"severity": "blocker", "rule": "format", "detail": b} for b in bad]


def check(c: dict, cfg: dict) -> list[dict]:
    found = malformed(c, cfg)
    if found:
        return found

    def flag(ok: bool, severity: str, rule: str, detail: str) -> None:
        if not ok:
            found.append({"severity": severity, "rule": rule, "detail": detail})

    # Naming: {program}_{platform}_{tier}_{segment}_{stage}_{offer}_{yyyymm}
    parts = c["name"].split("_")
    fields = dict(zip(cfg["name_fields"], parts))
    flag(len(parts) == len(cfg["name_fields"]), "blocker", "naming", f"expected {'_'.join(cfg['name_fields'])}")
    code = cfg["platform_codes"][c["platform"]]
    flag(fields.get("platform") == code, "blocker", "naming", f"platform code should be '{code}'")
    if len(parts) == len(cfg["name_fields"]):
        for field, allowed in cfg["name_values"].items():
            flag(fields[field] in allowed, "blocker", "naming",
                 f"{field} '{fields[field]}' isn't one of {', '.join(allowed)}")
        month = fields["yyyymm"]
        real_month = len(month) == 6 and month.isdigit() and 1 <= int(month[4:]) <= 12
        flag(real_month, "blocker", "naming", f"'{month}' isn't a month like 202701")
        flag(not real_month or month >= f"{data.as_of():%Y%m}", "blocker", "naming", f"{month} is in the past")

    for ad in c["ads"]:
        url = urlparse(ad["url"])
        values = parse_qs(url.query)
        query = {k: v[0] for k, v in values.items()}
        flag(all(len(v) == 1 for v in values.values()), "blocker", "utm", f"{ad['id']}: the same parameter appears twice")
        flag(url.scheme == "https", "blocker", "url", f"{ad['id']}: not https")
        flag(url.hostname in cfg["allowed_domains"], "blocker", "url", f"{ad['id']}: {url.hostname} isn't our domain")
        want = {"utm_source": c["platform"], "utm_medium": cfg["utm_medium"][c["platform"]],
                "utm_campaign": c["name"], "utm_content": ad["id"]}
        for key, value in want.items():
            flag(query.get(key) == value, "blocker", "utm", f"{ad['id']}: {key} is {query.get(key)!r}, want {value!r}")

    ids = [ad["id"] for ad in c["ads"]]
    flag(len(ids) == len(set(ids)), "blocker", "creative", "two ads share an id, so results can't be told apart")
    flag(bool(ids), "blocker", "creative", "no ads")
    missing = set(cfg["required_exclusions"]) - set(c["exclusions"])
    flag(not missing, "blocker", "exclusions", f"missing {', '.join(sorted(missing))}")
    flag(c["conversion_goal"] in cfg["conversion_goals"], "blocker", "tracking",
         f"conversion goal is {c['conversion_goal']!r}; use one of {', '.join(cfg['conversion_goals'])}")
    flag(bool(c["locations"]) and all(c["locations"]), "blocker", "geo", "no locations set, so it could serve anywhere")
    flag(0 < c["daily_budget"] <= cfg["max_daily_budget"], "blocker", "budget",
         f"${c['daily_budget']} a day is outside 0-{cfg['max_daily_budget']}")
    flag(c["starting_status"] == "paused", "blocker", "status", "must be created paused, then switched on by a person")
    flag(len(c["ads"]) >= cfg["min_ads"], "warning", "creative", f"{len(c['ads'])} ads; want {cfg['min_ads']}+")

    if fields.get("program") == "abm":
        flag(not c.get("audience_expansion"), "blocker", "abm", "audience expansion is on; it leaves the account list")
        flag(not c.get("partner_network"), "warning", "abm", "partner network is on; check placement quality")
        flag(c.get("audience_reach", 0) >= cfg["min_abm_reach"], "warning", "abm",
             f"reach {c.get('audience_reach', 'not given')} is under {cfg['min_abm_reach']}; it may not serve")
    if c["platform"] == "stackadapt":
        flag(bool(c.get("frequency_cap")), "blocker", "programmatic", "no frequency cap")
        flag(bool(c.get("site_list")), "warning", "programmatic", "no site allow list or block list")
    return found


def run(campaigns: list[dict] | None = None) -> list[dict]:
    cfg, results = data.config("launch_qa"), []
    for c in data.load_json("launch_drafts") if campaigns is None else campaigns:
        issues = check(c, cfg)
        blockers = sum(i["severity"] == "blocker" for i in issues)
        results.append({"name": c.get("name", "(no name)"), "platform": c.get("platform", ""), "issues": issues,
                        "status": "blocked" if blockers else "review" if issues else "ready"})
    return results
