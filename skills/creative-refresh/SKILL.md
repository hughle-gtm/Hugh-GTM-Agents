---
name: creative-refresh
description: Detect ad fatigue with a statistical test on click-through rate plus frequency, and decide whether to refresh the ad, widen the audience, or leave it alone. Use when CTR is falling, frequency is high, someone asks "is this ad tired?", or on a weekly creative health check.
license: MIT
metadata:
  author: Hugh Le
---
# Refresh tired creative, leave healthy creative alone

**Goal:** replace ads that are really wearing out, and don't kill a good ad over a slow week.

Run `python3 -m gtm_agents fatigue`. Settings: `config/creative.toml`. Code: `gtm_agents/fatigue.py`.

## The test

Compare the ad's first 7 days with its last 7 complete days.

| Status | Rule | Do this |
|---|---|---|
| `refresh` | CTR down 30%+ **and** z of 2 or more | Brief a replacement |
| `watch` | CTR holds, frequency over the platform's level | Widen the audience. The ad is fine |
| `healthy` | Anything else | Nothing |
| `too_new` | Under 14 days live | Wait |
| `not_enough_data` | Under 3,000 impressions in a window | Wait, or combine ads |

The z-score asks whether a drop this size could be chance at this volume. On a small LinkedIn ad, a 20% dip often is.

## Steps

1. Run the test. Read `refresh` and `watch` first.
2. Rule out other causes: did the audience, bid, placement mix or landing page change the same week? If yes, the creative may be innocent.
3. For each `refresh`, write a brief that names the **tired angle** and asks for a different one. A new headline on the same idea wears out faster.
4. Produce variants with `creative-production` and check the new campaign draft with `launch-qa`.
5. Put the replacement live. **Then** propose pausing the old ad. Never leave the ad group empty.
6. After 14 days, compare the new ad with the old one's launch week, not with its tired last week.

## Worked example (sample data)

- **cr-01, refresh.** "Your on-call rota is a retention problem": CTR 0.83% to 0.46%, z 3.8, frequency 4.6. It was a pain angle, so brief a proof or data angle.
- **cr-04, watch.** Frequency 5.2, but CTR has held at about 0.7%. The audience (open opportunities) is small. Replacing the ad would fix nothing.
- **cr-03, healthy.** CTR is down 14%, z 0.9. That's noise. Leave it.

## Common mistakes

- **Refreshing on a calendar.** Some ads last six months, some last two weeks.
- **Judging on CTR alone.** If a "tired" ad still brings opportunities at target cost, keep it until the replacement beats it.
