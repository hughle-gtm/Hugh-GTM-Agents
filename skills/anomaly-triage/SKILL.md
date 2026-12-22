---
name: anomaly-triage
description: Detect and diagnose unusual ad performance - spend spikes, CPC or CTR shifts, campaigns that stopped serving, and broken conversion tracking - and separate real problems from noise. Use for daily monitoring, "why did conversions drop", sudden CPL changes, or before trusting any performance number.
license: MIT
metadata:
  author: Hugh Le
---
# Triage ad anomalies

**Goal:** a short list each morning of things that are really wrong, in the order to fix them.

Run `python3 -m gtm_agents anomalies`. Settings: `config/anomalies.toml`. Code: `gtm_agents/anomalies.py`.

## How it decides

- Compares yesterday with the median of the 28 days before. The median and MAD ignore old outliers, so last week's spike doesn't hide today's.
- Alerts only when a move is both **unusual** (z of 3.5 or more) and **big** (40% or more).
- Tests tracking separately. It multiplies recent clicks by the normal conversion rate. If 4 or more conversions were expected and none came, tracking is the first suspect.

## Severity and first response

| Alert | Severity | First check |
|---|---|---|
| `tracking_break` | Critical | Did the site ship a release? Does the tag still fire on the thank-you page? |
| `no_data` | High | The import for that day failed. Nothing else was checked |
| `not_serving` | High | Billing, disapprovals, end date, empty audience |
| `spend` up | High | Budget or bid edits, new placements, a shared budget |
| `spend` down | Medium | Lost auctions, audience shrank, limited approval |
| `cpc` | Medium | Bid strategy change, a new competitor, match type drift |
| `ctr` | Medium | Placement mix, creative swap, bot traffic when it's *up* |

## Diagnose in this order

1. **Is the data right?** Late imports and time zones are common causes of a false "drop". Compare with the platform's own screen.
2. **Did we do it?** Read the platform's change history for the last 72 hours.
3. **Did the site do it?** Releases, form changes, consent banner changes.
4. **One campaign or many?** One means campaign settings. All of a platform means the account or billing. All platforms means the site or tracking.
5. **Did the market do it?** Holidays, news, a competitor's launch. Conclude this last, because it's the comfortable answer.

## Write it up like this

```
What:      0 conversions in 4 days on the main search campaign, 5 expected
Since:     2026-12-11
Likely:    tracking, because clicks and spend are normal
Checked:   daily numbers for this and the other Google campaigns (the others still convert)
Couldn't:  see the platform's change history or tag diagnostics
Do now:    test that the tag fires; hold budget changes on this campaign
Not known: whether real leads were lost, or only not counted. Check form fills in the CRM
```

Only list a check you really did. Always include "Not known". An alert that sounds sure and is wrong gets the next one ignored.

## Common mistakes

- **Pausing the campaign.** If tracking broke, the ads may be fine, and pausing loses real leads.
- **Alerting on everything.** If the team sees ten a day, they read none.
