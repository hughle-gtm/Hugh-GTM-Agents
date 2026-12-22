---
name: pipeline-reporting
description: Connect ad spend to qualified pipeline by account, with clear sourced versus influenced definitions, and write a short decision-first report. Use for weekly or monthly demand gen reports, channel comparison, attribution questions, or explaining to Sales and finance what marketing contributed.
license: MIT
metadata:
  author: Hugh Le
---
# Report pipeline people believe

**Goal:** a report the CFO can't pick apart, that ends in a decision.

Run `python3 -m gtm_agents report`. Code: `gtm_agents/report.py`. SQL: `warehouse/04_questions.sql`.

## Say what the words mean, every time

| Word | Meaning here | Can you add it across platforms? |
|---|---|---|
| **Sourced** | The platform had the account's **last** paid visit in the 90 days before the opportunity opened | Yes. Each opportunity counts once |
| **Influenced** | The account had **any** paid visit from the platform in those 90 days | **No.** Platforms overlap |

Only qualified opportunities count, and only visits from **before** the opportunity opened. Without that rule, ads shown to an open deal take credit for creating it.

## Steps

1. Check identity coverage and open anomalies first. If either is off, say so at the top or don't send it.
2. Join spend to opportunities by account. A buying group rarely clicks and fills the form as the same person.
3. Compare over a window longer than your sales cycle. A 30-day view flatters search and punishes everything that warms accounts up.
4. Write it in this order:

```
1. The answer in one sentence: ahead, behind, and why
2. Pipeline and spend, against target if there is one
3. Platform table, with the two definitions under it
4. What changed since the last report, if you have it, and what we think caused it
5. Decisions needed, each with a recommendation
6. What we don't know
```

5. Keep it to one page.

## Worked example (sample data)

LinkedIn shows **$0 sourced** and **$310,000 influenced**. Both are true. It reached accounts early, and another platform had the last visit. Reading only "sourced", you'd cut it. Reading only "influenced", you'd overpay for it.

What settles it is a test: hold out a random part of the tier 1 list from LinkedIn for a quarter, and compare how many opportunities each group opens.

## Common mistakes

- **Adding up influenced pipeline.** In the sample it comes to far more than the pipeline that exists.
- **Counting ad views as influence.** This repo only counts visits. If you add view-through, report it on its own line.
- **Small numbers with big conclusions.** Four opportunities isn't a trend. Say how many there were.
