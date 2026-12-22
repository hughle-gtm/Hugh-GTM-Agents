---
name: budget-pacing
description: Project month-end ad spend per campaign and propose capped budget increases, decreases or reallocations that respect efficiency, learning periods and delivery limits. Use for daily or weekly pacing checks, "are we on track to spend", underspending campaigns, or deciding where extra budget should go.
license: MIT
metadata:
  author: Hugh Le
---
# Pace budgets without wrecking performance

**Goal:** land the month within 7% of plan and never buy bad results just to hit a spend number.

Run `python3 -m gtm_agents pacing`, then `propose`. Settings: `config/pacing.toml`. Code: `gtm_agents/pacing.py`.

## The maths

```
projected   = spent so far this month + (average of last 7 days x days left)
pace        = projected / monthly budget
ideal daily = (budget - spent so far) / days left
move        = toward ideal daily, at most 20% at a time
```

Use complete days only. Today's half-day makes everything look slow.

## The decision, in order

| # | Question | If yes | Verdict |
|---|---|---|---|
| 1 | Within 7% of plan? | Leave it | `on_pace` |
| 2 | Budget changed in the last 4 days? | Leave it | `cooldown` |
| 3 | Over pace? | Step down, up to 20% | `decrease` |
| 4 | Under pace, but not spending what it already has? | More budget does nothing. Look at bids, audience size, disapprovals | `constrained` |
| 5 | Under pace, and cost per conversion over target? | Don't feed it. Move the money | `hold` |
| 6 | Under pace, spending in full, and at or under target? | Step up, up to 20% | `increase` |

Most pacing tools stop at "under pace, so raise the budget". Steps 4 and 5 are the ones that save money.

**A campaign with a critical or high alert shows as `frozen` and gets no budget proposal.** If tracking is broken, its cost per conversion is fiction.

## Steps

1. Run `anomalies` first, then `pacing`.
2. For `hold` and `constrained`, work out the money they won't use. Offer it to campaigns marked `increase`, best cost per conversion first.
3. Queue proposals. Each shows before, after, spend to date, projection and cost per conversion.
4. A person approves. Budget moves are never automatic here.
5. Check 3 days later that the change did what you expected.

## Worked example (sample data)

- **PagerDuty-alternative search, increase $140 to $168.** On track for 71% of budget, $124 per conversion against a $220 target. The gap is bigger, but the step is capped.
- **Healthcare downtime report, hold.** Also behind, at 72%. But it pays $1,014 per conversion against $350. Forcing spend would make it worse.
- **Connected TV, constrained.** It spends 54% of its daily budget, so the budget isn't the problem.

## Platform behavior to remember

- Google can spend up to 2x the average daily budget on one day, and caps the month at 30.4x ([Google](https://support.google.com/google-ads/answer/10486637)). One high day isn't overspend.
- Budget units differ: Google uses micros ($50 is `50000000`), Meta uses cents (`5000`), LinkedIn a decimal string (`"50.00"`). Mixing them up is the most expensive bug in this field, so `tests/test_agents.py` checks it.
