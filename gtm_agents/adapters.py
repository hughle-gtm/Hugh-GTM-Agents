"""Render an approved proposal as the API request each platform expects. Nothing here sends anything.

That is deliberate: read the request, compare it with the platform's current docs, then wire up sending in a
separate process that holds the write credentials. `checked` says how far each shape was checked
(nothing here has been run against a live ad account); docs/platform-notes.md has the sources.
"""
from __future__ import annotations

from .actions import Proposal

GOOGLE = "https://googleads.googleapis.com/v26"
DATA_MANAGER = "https://datamanager.googleapis.com/v1"
LINKEDIN = "https://api.linkedin.com/rest"
LINKEDIN_VERSION = "202611"
META = "https://graph.facebook.com/v25.0"
REDDIT = "https://ads-api.reddit.com/api/v3"


def batches(items: list, size: int):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def request(method, url, body, checked, headers=None) -> dict:
    return {"method": method, "url": url, "headers": headers or {}, "body": body, "checked": checked}


def manual(p: Proposal, note: str) -> dict:
    return {"method": "MANUAL", "url": "", "headers": {}, "body": {"entity": p.entity_id, "change": p.after},
            "checked": note}


def render_google(p: Proposal) -> list[dict]:
    customer = "{customer_id}"
    if p.type.startswith("budget_"):
        return [request("POST", f"{GOOGLE}/customers/{customer}/campaignBudgets:mutate", {
            "operations": [{"updateMask": "amount_micros", "update": {
                "resourceName": f"customers/{customer}/campaignBudgets/{{budget_id of {p.entity_id}}}",
                "amountMicros": str(round(p.after * 1_000_000))}}],
            "validateOnly": True}, "check against current reference")]
    if p.type == "add_negative":
        return [request("POST", f"{GOOGLE}/customers/{customer}/campaignCriteria:mutate", {
            "operations": [{"create": {
                "campaign": f"customers/{customer}/campaigns/{p.entity_id}", "negative": True,
                "keyword": {"text": p.after["text"], "matchType": p.after["match"].upper()}}}],
            "validateOnly": True}, "check against current reference")]
    if p.type == "add_keyword":
        return [request("POST", f"{GOOGLE}/customers/{customer}/adGroupCriteria:mutate", {
            "operations": [{"create": {
                "adGroup": f"customers/{customer}/adGroups/{p.after['ad_group_id']}", "status": "PAUSED",
                "keyword": {"text": p.after["text"], "matchType": p.after["match"].upper()}}}],
            "validateOnly": True}, "check against current reference")]
    if p.type in ("audience_sync", "consent_removal"):
        out = []
        for verb, members in (("ingest", p.after["add"]), ("remove", p.after["remove"])):
            for chunk in batches(members, 10_000):
                body = {
                    "destinations": [{"operatingAccount": {"accountType": "GOOGLE_ADS", "accountId": customer},
                                      "productDestinationId": f"{{user_list_id of {p.entity_id}}}"}],
                    "audienceMembers": [{"userData": {"userIdentifiers": [{"emailAddress": h}]}} for h in chunk],
                    "encoding": "HEX", "validateOnly": True}
                if verb == "ingest":
                    body["consent"] = {"adUserData": "CONSENT_GRANTED", "adPersonalization": "CONSENT_GRANTED"}
                    body["termsOfService"] = {"customerMatchTermsOfServiceStatus": "ACCEPTED"}
                out.append(request("POST", f"{DATA_MANAGER}/audienceMembers:{verb}", body, "top-level fields matched to docs Dec 2026; confirm the nested ones"))
        return out
    return [manual(p, "no template")]


def render_linkedin(p: Proposal) -> list[dict]:
    headers = {"LinkedIn-Version": LINKEDIN_VERSION, "X-Restli-Protocol-Version": "2.0.0"}
    if p.type.startswith("budget_"):
        return [request("POST", f"{LINKEDIN}/adAccounts/{{ad_account_id}}/adCampaigns/{p.entity_id}",
                        {"patch": {"$set": {"dailyBudget": {"amount": f"{p.after:.2f}", "currencyCode": "USD"}}}},
                        "check against current reference", headers | {"X-RestLi-Method": "PARTIAL_UPDATE"})]
    if p.type in ("audience_sync", "consent_removal"):
        elements = [{"action": a, "companyWebsiteDomain": d}
                    for a, key in (("ADD", "add"), ("REMOVE", "remove")) for d in p.after[key]]
        return [request("POST", f"{LINKEDIN}/dmpSegments/{{segment_id of {p.entity_id}}}/companies",
                        {"elements": chunk}, "confirm field names and batch size",
                        headers | {"X-RestLi-Method": "BATCH_CREATE"}) for chunk in batches(elements, 1_000)]
    return [manual(p, "no template")]


def render_meta(p: Proposal) -> list[dict]:
    if p.type.startswith("budget_"):
        return [request("POST", f"{META}/{p.entity_id}", {"daily_budget": round(p.after * 100)},
                        "check against current reference; minor units, so $50 is 5000")]
    if p.type in ("audience_sync", "consent_removal"):
        return [request(method, f"{META}/{{audience_id of {p.entity_id}}}/users",
                        {"payload": {"schema": ["EMAIL"], "data": [[h] for h in chunk]}}, "matched to docs Dec 2026")
                for method, key in (("POST", "add"), ("DELETE", "remove"))
                for chunk in batches(p.after[key], 10_000)]
    return [manual(p, "no template")]


def render_reddit(p: Proposal) -> list[dict]:
    if p.type in ("audience_sync", "consent_removal"):
        return [request("PATCH", f"{REDDIT}/custom_audiences/{{audience_id of {p.entity_id}}}/users",
                        {"data": {"action_type": action, "column_order": ["EMAIL_SHA256"],
                                  "user_data": [[h] for h in chunk]}}, "confirm field names")
                for action, key in (("ADD", "add"), ("REMOVE", "remove")) for chunk in batches(p.after[key], 2_500)]
    return [manual(p, "confirm the budget field and its unit in the Ads API v3 reference first")]


def render_stackadapt(p: Proposal) -> list[dict]:
    return [manual(p, "GraphQL API. Introspect the schema with your token and build the mutation from that")]


RENDERERS = {"google": render_google, "linkedin": render_linkedin, "meta": render_meta,
             "reddit": render_reddit, "stackadapt": render_stackadapt}


def render(p: Proposal) -> list[dict]:
    # A brief is work for the creative-producer agent, not a call to an ad platform.
    if p.type == "creative_refresh_brief":
        return []
    return RENDERERS[p.platform](p)
