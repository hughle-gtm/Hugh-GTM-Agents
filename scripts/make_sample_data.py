"""Generate the made-up sample data in data/sample/. Same seed, same files.

Every company, person and number is invented. Domains use the reserved .example ending and IPs come from
ranges reserved for documentation. A few problems are planted on purpose so the agents have something to find.
"""
from __future__ import annotations

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "sample"
TODAY = date(2026, 12, 15)
rng = random.Random(7)


def write(name, records):
    with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


def ago(days):
    return TODAY - timedelta(days=days)


# --- Accounts -------------------------------------------------------------------------------------------------
# heat: how much the account has been doing lately (0 none .. 4 very active)
SPEC = [
    ("Quillbank", "fintech", 2400, "US", "kubernetes|pagerduty", "prospect", 4, "engaged"),
    ("Harborpay", "fintech", 1800, "US", "kubernetes|datadog", "prospect", 4, "mqa"),
    ("Medlantern", "healthcare", 5200, "US", "pagerduty", "prospect", 4, "aware"),
    ("Fernhollow Health", "healthcare", 3100, "US", "datadog", "prospect", 3, "aware"),
    ("Cartwheel", "ecommerce", 1200, "US", "kubernetes|pagerduty", "prospect", 3, "engaged"),
    ("Stackmoor", "saas", 900, "US", "kubernetes|datadog", "prospect", 4, "engaged"),
    ("Larkfield Systems", "saas", 640, "CA", "pagerduty", "prospect", 3, "engaged"),
    ("Brightledger", "fintech", 4100, "UK", "kubernetes", "prospect", 3, "aware"),
    ("Pinecrest Clinics", "healthcare", 7800, "US", "none", "prospect", 2, "unaware"),
    ("Tidewater Goods", "ecommerce", 2600, "US", "datadog", "prospect", 2, "aware"),
    ("Orbitdesk", "saas", 350, "US", "pagerduty", "prospect", 2, "aware"),
    ("Mapleforge", "saas", 1500, "CA", "kubernetes", "prospect", 2, "unaware"),
    ("Copperline Bank", "fintech", 8800, "US", "pagerduty|datadog", "prospect", 1, "engaged"),
    ("Wrenhouse", "ecommerce", 480, "UK", "kubernetes", "prospect", 1, "unaware"),
    ("Saltmarsh Labs", "saas", 260, "US", "datadog", "prospect", 1, "unaware"),
    ("Verdant Care", "healthcare", 1900, "US", "kubernetes", "prospect", 1, "mqa"),
    ("Northquay", "fintech", 720, "DE", "kubernetes", "prospect", 2, "aware"),
    ("Umberworks", "saas", 5400, "US", "datadog", "prospect", 0, "unaware"),
    ("Kestrel Retail", "ecommerce", 9400, "US", "pagerduty", "prospect", 0, "aware"),
    ("Juniper Vale", "healthcare", 420, "CA", "none", "prospect", 0, "unaware"),
    ("Slatebridge", "fintech", 1300, "US", "none", "prospect", 0, "unaware"),
    ("Foxglove Media", "media", 1100, "US", "datadog", "prospect", 1, "unaware"),
    ("Grainmill Logistics", "logistics", 3300, "US", "kubernetes", "prospect", 2, "unaware"),
    ("Tinderbox Games", "gaming", 600, "US", "kubernetes|pagerduty", "prospect", 2, "aware"),
    ("Oakhurst Freight", "logistics", 90, "US", "none", "prospect", 0, "unaware"),
    ("Pebble Agency", "agency", 45, "US", "none", "prospect", 3, "unaware"),
    ("Westmere College", "education", 2200, "US", "datadog", "prospect", 3, "unaware"),
    ("Ironvale", "saas", 2100, "US", "kubernetes|datadog", "prospect", 3, "opportunity"),
    ("Bluefin Payments", "fintech", 950, "US", "pagerduty", "prospect", 3, "opportunity"),
    ("Hollis Health", "healthcare", 6100, "US", "pagerduty", "prospect", 2, "opportunity"),
    ("Everline", "saas", 1700, "US", "kubernetes", "customer", 4, "customer"),
    ("Summit Cart", "ecommerce", 830, "US", "datadog", "customer", 3, "customer"),
    ("Pagewell Bank", "fintech", 2900, "UK", "kubernetes", "customer", 2, "customer"),
    ("Alertsmith", "saas", 400, "US", "kubernetes", "competitor", 2, "aware"),
]
accounts, contacts, ips = [], [], {}
ROLES = ["vp engineering", "sre lead", "platform engineer", "engineering manager", "cto"]
for n, (name, industry, employees, region, tech, status, heat, prev) in enumerate(SPEC):
    slug = name.lower().replace(" ", "")
    domain = f"{slug}.example"
    accounts.append({"domain": domain, "name": name, "industry": industry, "employees": employees, "region": region,
                     "tech": tech, "crm_status": status, "prev_stage": prev,
                     "alias_domains": f"{slug}-group.example" if n % 9 == 0 else "",
                     "est_reach": max(20, employees // 12)})
    ips[domain] = [f"203.0.113.{n * 3 + 1}", f"203.0.113.{n * 3 + 2}"]
    for k, role in enumerate(ROLES[: 2 + n % 4]):
        contacts.append({"email": f"person{k + 1}@{domain}", "domain": domain, "role": role,
                         "ads_consent": "yes" if rng.random() < 0.8 else "no"})
contacts[[c["email"] for c in contacts].index("person2@harborpay.example")]["ads_consent"] = "withdrawn"
write("accounts", accounts)
write("contacts", contacts)

# --- IP lookups: two providers, with gaps, a conflict, a low-confidence match and non-business traffic ----------
lookups = []
for n, a in enumerate(accounts):
    for ip in ips[a["domain"]]:
        lookups.append({"ip": ip, "provider": "provider_a", "domain": a["domain"], "confidence": round(rng.uniform(.82, .98), 2), "ip_type": "business"})
        if n % 3:
            lookups.append({"ip": ip, "provider": "provider_b", "domain": a["alias_domains"] or a["domain"], "confidence": round(rng.uniform(.6, .95), 2), "ip_type": "business"})
lookups += [
    {"ip": "198.51.100.10", "provider": "provider_a", "domain": "quillbank.example", "confidence": .91, "ip_type": "business"},
    {"ip": "198.51.100.10", "provider": "provider_b", "domain": "harborpay.example", "confidence": .88, "ip_type": "business"},
    {"ip": "198.51.100.11", "provider": "provider_a", "domain": "umberworks.example", "confidence": .42, "ip_type": "business"},
    {"ip": "198.51.100.12", "provider": "provider_a", "domain": "bigisp.example", "confidence": .99, "ip_type": "isp"},
    {"ip": "198.51.100.13", "provider": "provider_a", "domain": "cloudhost.example", "confidence": .99, "ip_type": "hosting"},
]
write("ip_lookups", lookups)

# --- Web and product events (PostHog-shaped) --------------------------------------------------------------------
PAID = [("google", "cpc"), ("linkedin", "paid_social"), ("stackadapt", "programmatic"), ("meta", "paid_social"), ("reddit", "paid_social")]
MIX = {0: [], 1: ["page_view"], 2: ["page_view", "docs_view", "ad_click"],
       3: ["page_view", "docs_view", "pricing_view", "ad_click", "content_download"],
       4: ["page_view", "docs_view", "pricing_view", "ad_click", "content_download", "webinar_attended", "signup", "demo_request"]}
COUNT = {0: 0, 1: 5, 2: 14, 3: 26, 4: 38}
events = []


def event(visitor, email, name, ip, days, source="", medium=""):
    ts = f"{ago(days)}T{rng.randint(8, 19):02d}:{rng.randint(0, 59):02d}:00"
    events.append({"event_id": f"e{len(events) + 1:05d}", "ts": ts, "visitor_id": visitor, "email": email, "event": name,
                   "ip": ip, "utm_source": source, "utm_medium": medium})


for a, spec in zip(accounts, SPEC):
    heat, domain = spec[6], a["domain"]
    people = [c["email"] for c in contacts if c["domain"] == domain][: 1 + heat]
    for _ in range(COUNT[heat]):
        k = rng.randrange(max(len(people), 1))
        name = rng.choice(MIX[heat])
        # Heavier signals identify the visitor; everything they did before gets stitched to them.
        email = people[k] if name in ("content_download", "webinar_attended", "signup", "demo_request") else ""
        src = rng.choices(PAID, weights=[45, 25, 20, 5, 5])[0] if name == "ad_click" or rng.random() < .15 else ("", "")
        event(f"v-{a['domain'].split('.')[0]}-{k}", email, name, rng.choice(ips[domain]), rng.randint(1, 60 if heat < 3 else 30), *src)
for n in range(160):   # traffic nobody can place
    event(f"v-anon-{n}", "someone@gmail.com" if n % 20 == 0 else "", rng.choice(["page_view", "page_view", "docs_view"]),
          rng.choice(["198.51.100.10", "198.51.100.11", "198.51.100.12", "198.51.100.13", "192.0.2.50"]), rng.randint(1, 60))
for n in range(30):    # one person refreshing pricing all day must not look like a buying group
    event("v-refresher", "", "pricing_view", ips["slatebridge.example"][0], 1)

# --- Opportunities, each with real visits before it opened -------------------------------------------------------
opps = []
OPPS = [("ironvale", 21, 64000, "open", "yes", ["linkedin", "google"]), ("bluefinpayments", 12, 38000, "open", "yes", ["google"]),
        ("hollishealth", 33, 120000, "open", "yes", ["linkedin", "stackadapt"]), ("everline", 40, 52000, "won", "yes", ["google"]),
        ("summitcart", 28, 24000, "won", "yes", ["stackadapt", "google"]), ("pagewellbank", 45, 88000, "won", "yes", ["stackadapt", "linkedin"]),
        ("tinderboxgames", 18, 15000, "lost", "no", ["reddit"])]
for slug, days, amount, status, qualified, sources in OPPS:
    domain = f"{slug}.example"
    opps.append({"opp_id": f"opp-{len(opps) + 1:03d}", "domain": domain, "created": str(ago(days)), "amount": amount,
                 "status": status, "qualified": qualified})
    for k, s in enumerate(sources):
        event(f"v-{slug}-0", "", "ad_click", ips[domain][0], days + 14 - k * 6, s, dict(PAID)[s])
write("opportunities", opps)
write("events", sorted(events, key=lambda e: e["ts"]))

# --- Third-party intent, weekly ----------------------------------------------------------------------------------
intent = []
for a, spec in zip(accounts, SPEC):
    if spec[6] >= 2 or a["name"] in ("Umberworks", "Copperline Bank"):
        for w in range(3):
            intent.append({"domain": a["domain"], "week": str(ago(1 + 7 * w)), "topic": rng.choice(["incident-response", "on-call-management", "observability", "crm"]),
                           "score": min(100, 25 + spec[6] * 14 + rng.randint(0, 20))})
write("intent", intent)

# --- What each platform's audience holds today -------------------------------------------------------------------
HELD = {"li-tier1-warm": [("harborpay", 1), ("copperlinebank", 5), ("verdantcare", 20), ("everline", 2), ("cartwheel", 1), ("quillbank", 1), ("brightledger", 1), ("tidewatergoods", 1)],
        "sa-warm-up": [("umberworks", 1), ("wrenhouse", 1), ("saltmarshlabs", 1), ("slatebridge", 1), ("junipervale", 1), ("kestrelretail", 1), ("mapleforge", 1), ("verdantcare", 1), ("pinecrestclinics", 1)],
        "li-air-cover": [("ironvale", 1)], "ga-warm-contacts": [("harborpay", 1), ("stackmoor", 1), ("summitcart", 28)],
        "meta-displace": [("orbitdesk", 1)]}
write("audience_membership", [{"audience_id": k, "domain": f"{s}.example", "last_qualified": str(ago(d))} for k, v in HELD.items() for s, d in v])

# --- Campaigns and 45 days of daily performance -------------------------------------------------------------------
# id, platform, name, daily, monthly, target cpa, base spend share of daily, cpc, ctr, conv rate, days since budget change
CAMPS = [
    ("1001", "google", "search_ga_all_all_all_incident-software_202612", 220, 6800, 220, 1.0, 11.0, .052, .065, 20),
    ("1002", "google", "search_ga_all_all_all_pagerduty-alternative_202612", 140, 6000, 220, .98, 9.5, .061, .07, 15),
    ("1003", "google", "search_ga_all_all_all_brand_202612", 40, 1240, 60, 1.0, 2.1, .18, .09, 40),
    ("2001", "linkedin", "abm_li_t1_fintech_engaged_roi-guide_202612", 180, 4300, 400, 1.0, 13.0, .0065, .035, 12),
    ("2002", "linkedin", "abm_li_t1_healthcare_aware_downtime-report_202612", 150, 6200, 350, .97, 12.0, .006, .014, 18),
    ("2003", "linkedin", "abm_li_t1_software_opportunity_customer-proof_202612", 60, 2500, 400, .97, 14.0, .007, .04, 2),
    ("3001", "stackadapt", "abm_sa_t2_software_unaware_downtime-report_202612", 110, 3400, 300, 1.0, 3.2, .0022, .012, 25),
    ("3002", "stackadapt", "abm_sa_t1_fintech_unaware_ctv-story_202612", 90, 3600, 300, .55, 3.6, .0018, .013, 25),
    ("4001", "meta", "abm_me_t2_software_aware_webinar_202612", 45, 1400, 150, 1.0, 1.9, .011, .02, 30),
    ("5001", "reddit", "brand_rd_all_software_aware_on-call-stories_202612", 50, 1550, 200, 1.0, 1.4, .006, .009, 30),
]
campaigns, perf = [], []
for cid, platform, name, daily, monthly, cpa, use, cpc, ctr, cvr, changed in CAMPS:
    campaigns.append({"campaign_id": cid, "platform": platform, "name": name, "status": "active", "daily_budget": daily,
                      "monthly_budget": monthly, "target_cpa": cpa, "last_budget_change": str(ago(changed))})
    carry = rng.random()
    for d in range(45, 0, -1):
        spend = daily * use * rng.uniform(.94, 1.06)
        if cid == "5001" and d == 1:
            spend *= 2.6                                            # planted: spend spike
        clicks = max(1, round(spend / (cpc * rng.uniform(.93, 1.07))))
        carry += clicks * cvr * rng.uniform(.7, 1.3)
        conv = int(carry)
        carry -= conv
        if cid == "1001" and d <= 4:
            conv = 0                                                # planted: the conversion tag broke
        perf.append({"date": str(ago(d)), "platform": platform, "campaign_id": cid, "impressions": round(clicks / (ctr * rng.uniform(.95, 1.05))),
                     "clicks": clicks, "spend": round(spend, 2), "conversions": conv})
write("campaigns", campaigns)
write("daily_performance", perf)

# --- Creatives: launch CTR, CTR now, frequency, days live ----------------------------------------------------------
CREATIVES = [
    ("cr-01", "2001", "linkedin", "Your on-call rota is a retention problem", "pain", .0080, .0044, 4.6, 34),
    ("cr-02", "2001", "linkedin", "What an hour of downtime costs a bank", "cost", .0062, .0060, 2.1, 34),
    ("cr-03", "2002", "linkedin", "The 2026 healthcare downtime report", "report", .0061, .0050, 2.8, 30),
    ("cr-04", "2003", "linkedin", "How Everline cut its time to respond", "proof", .0072, .0071, 5.2, 28),
    ("cr-05", "3001", "stackadapt", "Incidents don't wait for stand-up", "pain", .0026, .0014, 8.3, 40),
    ("cr-06", "3001", "stackadapt", "Read the downtime report", "report", .0021, .0021, 3.0, 40),
    ("cr-07", "4001", "meta", "Live: a fire drill for your on-call team", "event", .0115, .0112, 2.2, 10),
    ("cr-08", "5001", "reddit", "Tell us your worst 3am page", "community", .0063, .0060, 1.9, 25),
]
creatives, creative_perf = [], []
for cid, camp, platform, headline, angle, start, now, freq, live in CREATIVES:
    creatives.append({"creative_id": cid, "campaign_id": camp, "platform": platform, "headline": headline, "angle": angle,
                      "launched": str(ago(live)), "frequency_7d": freq})
    for d in range(live, 0, -1):
        progress = min(1, max(0, (live - d - 7) / max(live - 14, 1)))
        imp = round({"linkedin": 1900, "stackadapt": 9000, "meta": 1800, "reddit": 4200}[platform] * rng.uniform(.9, 1.1))
        creative_perf.append({"date": str(ago(d)), "creative_id": cid, "impressions": imp,
                              "clicks": round(imp * (start + (now - start) * progress) * rng.uniform(.9, 1.1))})
write("creatives", creatives)
write("creative_performance", creative_perf)

# --- Search terms ---------------------------------------------------------------------------------------------------
TERMS = [("incident response software", "yes", 210, 2300, 14), ("incident management tool for sre", "no", 41, 430, 4), ("pagerduty alternative", "yes", 160, 1500, 12),
         ("pagerduty alternative for healthcare", "no", 19, 185, 2), ("incident response jobs", "no", 38, 402, 0), ("sre jobs remote", "no", 14, 120, 0),
         ("free incident report template", "no", 52, 495, 0), ("fire department incident command", "no", 35, 372, 0), ("on call software for hospitals", "no", 27, 260, 0),
         ("freelance incident consultant", "no", 6, 61, 0), ("lanternbase pricing", "no", 30, 64, 3), ("incident postmortem examples", "no", 12, 118, 0),
         ("incident management course", "no", 11, 90, 0), ("incident command course for sre teams", "no", 8, 75, 1), ("incident response definition", "no", 9, 80, 0), ("security incident response retainer", "no", 31, 348, 0)]
write("search_terms", [{"term": t, "campaign_id": "1002" if "pagerduty" in t else "1001", "ad_group_id": "9002" if "pagerduty" in t else "9001",
                        "is_keyword": k, "clicks": c, "cost": s, "conversions": v} for t, k, c, s, v in TERMS])

# --- Proof library, AI-written variants (some wrong on purpose) and launch drafts ---------------------------------------
proof = [
    {"id": "everline-mttr", "claim": "Everline cut time to respond by 38% in 90 days", "source": "Signed customer story, Oct 2026", "approved": True},
    {"id": "downtime-survey", "claim": "61% of 420 engineers surveyed were paged at night last month", "source": "Lanternbase survey, Sep 2026", "approved": True},
    {"id": "summit-savings", "claim": "Summit Cart saved $210000 a year", "source": "Sales call notes, not cleared with the customer", "approved": False},
]
variants = [
    {"id": "v1", "format": "linkedin_single_image", "angle": "proof", "proof_id": "everline-mttr", "fields": {"intro": "Everline's on-call team was drowning in alerts. 90 days later, time to respond was down 38%. Here's what they changed first.", "headline": "Everline cut time to respond by 38%"}},
    {"id": "v2", "format": "linkedin_single_image", "angle": "data", "proof_id": "downtime-survey", "fields": {"intro": "We asked 420 engineers about their last month on call. 61% were paged at night. See how your rota compares.", "headline": "The night-shift nobody signed up for"}},
    {"id": "v3", "format": "linkedin_single_image", "angle": "hype", "proof_id": "", "fields": {"intro": "Unlock the best incident response platform, trusted by 5000 teams.", "headline": "Revolutionary incident response"}},
    {"id": "v4", "format": "google_rsa", "angle": "category", "proof_id": "", "fields": {"headline": "Incident Response Software", "description": "Page the right engineer, open the right runbook and keep a timeline. Book a demo.", "path": "on-call"}},
    {"id": "v5", "format": "google_rsa", "angle": "switch", "proof_id": "", "fields": {"headline": "A Simpler PagerDuty Alternative For Teams", "description": "Move your schedules over in an afternoon. See the side-by-side comparison."}},
    {"id": "v6", "format": "stackadapt_native", "angle": "proof", "proof_id": "summit-savings", "fields": {"headline": "Summit Cart saved $210000 a year", "body": "See what changed when one team owned incidents end to end."}},
    {"id": "v7", "format": "linkedin_single_image", "angle": "proof", "proof_id": "everline-mttr", "fields": {"intro": "Everline's on-call team was drowning in alerts. 90 days later, time to respond was down 38%. Here's what they changed.", "headline": "Everline cut time to respond 38%"}},
]


def draft(platform, medium, name, ads, **extra):
    base = "https://www.lanternbase.example/lp/roi-guide"
    return {"name": name, "platform": platform, "daily_budget": 120, "starting_status": "paused", "locations": ["US", "CA"], "conversion_goal": "demo_request",
            "exclusions": ["customers", "competitors", "employees"], "audience_reach": 2400, "audience_expansion": False, "partner_network": False,
            "ads": [{"id": a, "url": f"{base}?utm_source={platform}&utm_medium={medium}&utm_campaign={name}&utm_content={a}"} for a in ads], **extra}


good = draft("linkedin", "paid_social", "abm_li_t1_fintech_engaged_roi-guide_202701", ["v1", "v2", "v8"])
bad = draft("stackadapt", "display", "ABM StackAdapt Fintech Jan", ["n1", "n2"], daily_budget=900, starting_status="active", exclusions=["competitors"], conversion_goal="")
bad["ads"][1]["url"] = "http://lanternbase-promo.example/lp?utm_source=stackadapt"
thin = draft("linkedin", "paid_social", "abm_li_t1_healthcare_opportunity_customer-proof_202701", ["v1", "v2", "v9"], audience_reach=140)
for name, payload in (("proof_library", proof), ("creative_variants", variants), ("launch_drafts", [good, bad, thin])):
    (OUT / f"{name}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {len(events)} events, {len(accounts)} accounts, {len(perf)} campaign days to {OUT}")
