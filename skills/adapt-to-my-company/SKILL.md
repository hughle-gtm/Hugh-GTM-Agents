---
name: adapt-to-my-company
description: Turn this example repo into a working setup for a real company by interviewing the user and rewriting the config files. Use when someone says "set this up for us", "adapt this to my company", "build mine", or asks how to start with their own accounts, ad platforms and CRM.
license: MIT
metadata:
  author: Hugh Le
---
# Adapt this repo to a real company

The code is generic. What makes it yours is `config/` and the CSV files it reads. This skill gets both right, in an order that gives the user something useful on day one.

## 1. Interview, one topic at a time

Ask these in order. Skip anything the user already told you. Offer your best guess for each so they can just say yes.

1. What do you sell, to whom, and what does a good customer look like (industry, size, tools they run, regions)?
2. Which ad platforms are live, and roughly what does each spend a month?
3. What counts as a conversion, and what counts as a qualified opportunity? Who decides?
4. What is an acceptable cost per conversion on each platform?
5. Which web analytics tool do you use, and does it know who logged-in or form-filling visitors are?
6. Do you have an IP-to-company provider? One or two?
7. Which changes may happen without a person looking? (Read them the defaults in `config/policy.toml`.)
8. Who approves money changes, and where do they want the daily brief?

## 2. Write the config

| Answer | File | What to change |
|---|---|---|
| 1 | `config/scoring.toml` `[fit]` | industries, size range, tools, regions, disqualifiers |
| 1 | `config/tags.toml` | segment rules (`seg:`) and plays (`play:`) |
| 1 | `config/search_terms.toml` | protected phrases: brand, product names, category terms |
| 2 | `config/launch_qa.toml` | platform codes, UTM mediums, budget ceiling |
| 3, 5 | `config/scoring.toml` `[signals]` | rename events to match the analytics tool |
| 4 | `data` `campaigns.csv` | `target_cpa` per campaign |
| 5, 6 | `config/identity.toml` | own domains, free email domains, confidence floor |
| 7 | `config/policy.toml` | autonomy per action type. Leave money on `approve` for the first month |

Show the user a diff of each file before you save it.

## 3. Bring in data without touching the sample

Copy the headers from `data/sample/` into a new folder **outside the repo**, or into `data/private/` (it's in `.gitignore`). Fill each file from an export. Then:

```bash
export GTM_DATA_DIR=data/private GTM_AS_OF=$(date +%F)
python3 -m gtm_agents score
```

Start with only `accounts.csv`, `events.csv`, `ip_lookups.csv`, `intent.csv` and `opportunities.csv`. Leave a file with just its header row if there's no source yet. The headers:

| File | Columns |
|---|---|
| `accounts.csv` | domain, name, industry, employees, region, tech, crm_status, prev_stage, alias_domains, est_reach |
| `events.csv` | event_id, ts, visitor_id, email, event, ip, utm_source, utm_medium |
| `ip_lookups.csv` | ip, provider, domain, confidence, ip_type |
| `intent.csv` | domain, week, topic, score |
| `opportunities.csv` | opp_id, domain, created, amount, status, qualified |
| `campaigns.csv` | campaign_id, platform, name, status, daily_budget, monthly_budget, target_cpa, last_budget_change |
| `daily_performance.csv` | date, platform, campaign_id, impressions, clicks, spend, conversions |

 Scoring works without intent.

## 4. Check it against reality before trusting it

Take the last 10 deals that closed and the last 10 that went nowhere. Score both sets as of two weeks **before** each opportunity opened (`GTM_AS_OF`). If the winners don't clearly outrank the rest, fix the weights before you build a single audience on them.

## 5. Go live in this order

1. Read-only for two weeks: scores, anomalies, pacing. Compare with what the team would have done.
2. Audiences on one platform.
3. Creative briefs and copy checks.
4. Budget proposals with approval.

## Rules

- Never commit real accounts, contacts, spend or keys. Check `git status` before every commit.
- Don't invent a value the user didn't give you. Leave the default and say it's a default.
