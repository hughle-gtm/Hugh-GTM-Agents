# Architecture

## The loop

Everything here is one loop, run daily:

```
observe  ->  decide  ->  check against policy  ->  approve  ->  act  ->  log  ->  observe
```

| Layer | Job | In this repo |
|---|---|---|
| Data | Events, companies, spend, deals in one place | `data/sample/`, `warehouse/` |
| Identity | Which company was that? | `identity.py` |
| Meaning | Score and tags | `scoring.py`, `tagging.py` |
| Decisions | What should change? | `audiences.py`, `pacing.py`, `fatigue.py`, `search_terms.py` |
| Checks | Is this safe and correct? | `anomalies.py`, `creative_lint.py`, `launch_qa.py` |
| Control | May this happen without a person? | `actions.py`, `config/policy.toml` |
| Output | The exact API request | `adapters.py` |
| Judgment | Why, so what, what next | `agents/`, `skills/` |

## Where the AI is, and where it isn't

| Work | Who does it | Why |
|---|---|---|
| Scores, pacing, significance tests | Code | Same input, same answer. You can test it |
| Limits and approvals | Code and a person | A prompt is a request, not a control |
| Sorting messy text: industries, search terms | A small, cheap model | High volume, easy to check |
| Diagnosis, ad copy, briefs, reports | A strong model | This is where judgment pays |

## Why a warehouse

Ad platforms each see their own slice, and each claims the same deal. A warehouse lets you ask one question across all of them: *what did this account do before the opportunity opened?*

- **PostHog** collects web and product events and knows who identified themselves.
- **ClickHouse** joins those events to accounts, intent, spend and deals, and scores them. It is built for exactly this: big scans over event tables.

At the time of writing, PostHog's batch exports don't list ClickHouse as a destination. Export to S3 and load from there. `warehouse/01_schema.sql` has the details.

You don't need either to start. The Python version runs on CSV exports and gives the same answer; `tests/test_warehouse.py` proves it.

## The data files

| File | One row is | Usual source |
|---|---|---|
| `accounts.csv` | A target account | CRM plus enrichment |
| `contacts.csv` | A person, with ad consent | CRM |
| `events.csv` | Something a visitor did | PostHog |
| `ip_lookups.csv` | One provider's answer for one IP | IP-to-company provider |
| `intent.csv` | Topic interest for an account, by week | Intent provider |
| `opportunities.csv` | A deal | CRM |
| `campaigns.csv`, `daily_performance.csv` | A campaign, and each of its days | Ad platform APIs |
| `creatives.csv`, `creative_performance.csv` | An ad, and each of its days | Ad platform APIs |
| `search_terms.csv` | A search that triggered an ad | Google Ads |
| `audience_membership.csv` | An account inside an audience now | Your own sync log |
