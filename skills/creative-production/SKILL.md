---
name: creative-production
description: Write B2B ad copy variants from an approved proof library, across distinct angles and platform formats, then lint them for length, unsupported claims, banned words and duplicates. Use to create new ads, LinkedIn or Google RSA copy, ABM segment versions, or to check AI-written ads before review.
license: MIT
metadata:
  author: Hugh Le
---
# Produce ad creative that survives review

**Goal:** variants that differ in idea, not just wording, where every number can be traced to something approved.

The model writes. The code checks. Run `python3 -m gtm_agents lint my_variants.json`. Rules: `config/creative.toml`. Code: `gtm_agents/creative_lint.py`.

## 1. Fill in the brief first

```
Audience:      which tag (e.g. seg:healthcare, stage:aware) and which job title
One idea:      the single thing they should remember
Proof:         a proof_id from proof_library.json, or "none"
Offer and page: what they get, and the URL
Format:        google_rsa | linkedin_single_image | meta_feed | reddit_promoted | stackadapt_native
Already tired: angles to avoid (from creative-refresh)
```

If the proof is "none", the ad can't contain a number. That is a rule, not a preference.

## 2. Write one variant per angle

| Angle | Opens with | Fits stage |
|---|---|---|
| Pain | A moment they recognize: "Paged at 3am for a disk alert?" | unaware, aware |
| Cost | What the problem costs, with proof | aware, engaged |
| Data | A finding from your own research | aware |
| Proof | What a named customer changed, and by how much | engaged, opportunity |
| Switch | How hard it is to leave what they use now | engaged, runs a competitor |
| Category | Plainly what the product is | search |

Write for the person who has the problem, in words they'd use at work. One idea per ad.

## 3. Lint before anyone reads it

The linter rejects:

- text over the format's limit
- any number that isn't in the cited proof
- proof that isn't approved for ads (an AE's call notes don't count)
- banned words such as "best", "revolutionary", "unlock"
- a variant more than 60% the same words as one already accepted

**What it can't catch:** a right number with a wrong meaning ("38% faster" isn't "38% less time"), claims without numbers, and copy that repeats an ad already live. Read for those yourself.

Fix and rerun until everything passes. Don't edit the config to get a pass.

## 4. Hand over for review

```
| id | angle | audience tag | copy | proof and source | what this tests |
```

A person approves the words and the image. Nothing goes live from here; `launch-qa` is next.

## Worked example (sample data)

`python3 -m gtm_agents lint` checks seven variants:

- **v1, v2, v4 pass.** v1 says "38%" and cites a signed customer story that says 38%.
- **v3 fails** on three banned words and "5000 teams", which nobody can source.
- **v5 fails** at 41 characters in a 30-character Google headline.
- **v6 fails** because its proof was never cleared with the customer.
- **v7 fails** as v1 with a word or two changed. Running both teaches you nothing.

## Images

Keep one template per angle with fixed logo, type and contrast. Change the headline and the subject. Check it at phone size, with the text readable in under two seconds. Never show a customer's logo without written permission.
