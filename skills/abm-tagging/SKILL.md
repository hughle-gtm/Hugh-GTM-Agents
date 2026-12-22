---
name: abm-tagging
description: Design and apply a namespaced ABM tag system (tier, segment, stage, intent, play, suppression) that drives audiences, campaign names, UTMs and reporting. Use when setting up account tiers, naming conventions, a tagging taxonomy, or when ad platforms, CRM and reports disagree about which accounts are which.
license: MIT
metadata:
  author: Hugh Le
---
# Tag every account once, use the tags everywhere

**Goal:** one shared vocabulary. The audience, the campaign name, the UTM and the report all use the same words, so results join up without a spreadsheet.

Run `python3 -m gtm_agents tag`. Rules: `config/tags.toml`. Code: `gtm_agents/tagging.py`.

## The namespaces

| Tag | Answers | One value only? | Set by |
|---|---|---|---|
| `tier:1` to `tier:3` | How much effort is this account worth? | Yes | Fit and size |
| `seg:fintech` | Which story do we tell? | Yes | Industry |
| `stage:mqa` | How warm is it? | Yes | The scorer |
| `play:sales-now` | What do we do next? | Yes | Stage plus fit |
| `intent:observability` | What is it researching? | No | The scorer |
| `tech:pagerduty` | What does it run today? | No | Enrichment |
| `sup:customer` | Must we leave it out of acquisition ads? | No | CRM |

## How rules work

```toml
[[rule]]
id = "tier-1"
tag = "tier:1"
when = { fit__gte = 85, employees__gte = 1000 }
```

- All conditions in a rule must hold.
- In a one-value namespace the **first** matching rule wins, so put the strictest first.
- Every tag keeps the id of the rule that set it. "Why is this tier 1?" always has an answer.
- `sup:` always beats everything else. One suppression tag removes the account from every acquisition audience.

## Plays: the tag that earns its keep

| Play | Who | What happens |
|---|---|---|
| `play:sales-now` | MQAs | Rep gets the account and the reasons today; proof-led LinkedIn ads |
| `play:displace-pagerduty` | Aware or engaged, runs the incumbent | Comparison page, switching content |
| `play:air-cover` | Open opportunity | Customer proof to the wider buying group until the deal closes |
| `play:warm-up` | Good fit, quiet | Programmatic and connected TV for reach |

## Carry the tags into campaign names

```
{program}_{platform}_{tier}_{segment}_{stage}_{offer}_{yyyymm}
abm_li_t1_fintech_engaged_roi-guide_202612
```

Use the same string as `utm_campaign`, and the ad id as `utm_content`. The warehouse can then split the name and report by tier, segment or stage, with no lookup table. The `launch-qa` skill blocks anything that doesn't fit.

## Steps to set it up

1. Write down the 5 to 8 decisions you make per account (which ads, which rep, which offer). Each needs a tag. Nothing else does.
2. Write rules. Run `tag`. Count accounts per tag.
3. Check the counts. If tier 1 has 400 accounts, it isn't tier 1. Tighten the rule.
4. Write the tags back to the CRM as one multi-select field, so Sales sees the same words.

## Common mistakes

- **Tags people set by hand.** They go stale in a month. If a person must set one, give it an owner and an expiry date.
- **A tag for every fact.** Facts are columns. A tag exists because it changes what you do.
- **Renaming a tag mid-quarter.** Old campaign names keep the old word. Add the new one, retire the old one at quarter end.
