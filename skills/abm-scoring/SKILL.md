---
name: abm-scoring
description: Score target accounts on fit, engagement and intent with time decay, and assign buying stages (aware, engaged, MQA, opportunity). Use to build or tune an ABM score in ClickHouse, PostHog or Python, replace a vendor's black-box score, explain why an account scored the way it did, or find sales-ready accounts.
license: MIT
metadata:
  author: Hugh Le
---
# Score accounts you can explain

**Goal:** one number per account that Sales trusts, because it comes with its reasons.

Run `python3 -m gtm_agents score`. Weights: `config/scoring.toml`. Code: `gtm_agents/scoring.py`. SQL: `warehouse/03_scoring.sql`.

## The formula

```
total      = 0.35 x fit + 0.45 x engagement + 0.20 x intent        (each 0-100; fit 0 forces total 0)

fit        = industry 35 + size 25 + tools they run 25 + region 15
engagement = 100 x (1 - e^(-raw / 60))
raw        = sum of  weight x 0.5^(age in days / half-life)  x  buying-group bonus
bonus      = 1 + 0.15 per extra person, up to 4
intent     = best topic score x 0.5^(age in days / 14)
```

Why each piece is there:

| Piece | Problem it solves |
|---|---|
| Half-life per signal | A demo request should stay warm for weeks. A page view shouldn't |
| One count per person, per signal, per day | One person refreshing pricing 30 times isn't 30 signals |
| Buying-group bonus | Four people reading docs beats one keen intern |
| The `1 - e^` curve | The tenth webinar matters less than the first, and nothing goes above 100 |
| Fit 0 forces total 0 | Agencies and students are often your most active visitors |

## Stages

First match wins: `customer` > `opportunity` (open deal) > `disqualified` > `mqa` > `engaged` > `aware` > `unaware`.

A marketing-qualified account (MQA) needs total 65+, engagement 50+ **and** two or more people. It stays an MQA until total falls under 55. Without that gap, accounts sitting near the line bounce in and out of audiences every day.

## Steps

1. Resolve events to accounts first (skill: `account-deanonymization`). Bad identity makes a bad score.
2. Set fit from your closed-won list, not from your wish list.
3. Score, then read the top 15 **with the `why` column**. Ask an AE if they'd call those accounts this week.
4. Tune one thing at a time. Change a weight, rerun, compare who moved.
5. If you also run the SQL, change `03_scoring.sql` too. `tests/test_warehouse.py` fails if the two disagree.

## Worked example (sample data)

- **Harborpay, 99.0, mqa.** Three people, led by demo requests, signups and downloads.
- **Slatebridge, aware.** One visitor loaded the pricing page 30 times in a day. That counts once.
- **Pebble Agency, 0, disqualified.** Very active and never a buyer. Fit 0 keeps it out.
- **Verdant Care, unaware.** It was an MQA. It went quiet, fell under 55, and lost the stage.

## Before you trust it

Backtest: score accounts as of two weeks before their opportunity opened, and compare with accounts that never opened one. If the top fifth of scores doesn't hold clearly more than a fifth of the opportunities, it isn't working.

## Known limit

"People" includes anonymous browsers matched by IP address, so one person on a phone and a laptop can count as two. Before a rep calls an account sitting on exactly 2 people, check that both are real.

## Common mistakes

- **Counting email opens.** Mail apps open them automatically. Use clicks and replies.
- **Letting the model set the score.** Use an LLM to explain a score or to sort messy industries. Keep the arithmetic in code, so the same input always gives the same answer.
- **Scoring people, then adding them up.** Large companies win by headcount. Score the account directly.
