---
name: dynamic-audiences
description: Build ad audiences from ABM tags and keep them in sync across LinkedIn, StackAdapt, Google Customer Match, Meta and Reddit, sending only adds and removes. Use for creating or refreshing matched audiences, account lists, customer suppression, consent withdrawals, or an audience too small to serve.
license: MIT
metadata:
  author: Hugh Le
---
# Dynamic audiences from tags

**Goal:** an account enters the right audience within a day of qualifying, and leaves when it should, with nobody uploading a CSV.

Run `python3 -m gtm_agents audiences` to see the plan, then `propose` to queue it. Definitions: `config/audiences.toml`. Code: `gtm_agents/audiences.py`.

## Know what each platform matches on

| Platform | Match key | Use it for |
|---|---|---|
| LinkedIn | Company domain or name, then filter by job function and seniority | The core of ABM |
| StackAdapt | Company domain | Reach: display, native, connected TV |
| Google Ads | Hashed email (Customer Match) | Search and YouTube to people you already know |
| Meta, Reddit | Hashed email | Retargeting known contacts |

You can't hand Google a list of companies the way you can LinkedIn. That is why the config has a `key` of `domain` or `email`.

## An audience is a rule

```toml
[[audience]]
id = "li-tier1-warm"
platform = "linkedin"
key = "domain"
all = ["tier:1"]
any = ["stage:engaged", "stage:mqa"]
min_reach = 300
```

## Sync steps

1. **Work out who should be in it** from today's tags.
2. **Compare with who is in it now.** Send only the difference.
3. **Suppress first.** A `sup:` tag (customer, competitor, disqualified) means out today, no grace.
4. **Let the others cool off.** An account that stops qualifying stays 14 days, so ads don't stop mid-journey.
5. **Check the size.** Under the minimum it won't serve. Widen the rule; don't raise the bid.
6. **Check the churn.** Over 40% in one run usually means upstream data broke, so it waits for a person. A change of 3 accounts or fewer goes ahead anyway.
7. **Record** who was added, who was removed, and which tag did it.

## Consent

| `ads_consent` | What happens |
|---|---|
| `yes` | Normalized (trim, lowercase), SHA-256 hashed, uploaded |
| `no` | Never sent anywhere, not even as a removal |
| `withdrawn` | Removed on the next run. It never waits for approval |

Hashing isn't anonymizing. The platform can still match the person, so you still need permission.

## Worked example (sample data)

`li-tier1-warm` plans +2 and -2, and holds 2 more in grace:

- **Removed:** Everline (now a customer, so immediate) and Verdant Care (cold for 20 days).
- **In grace:** Copperline Bank (stopped qualifying 5 days ago) and Tidewater Goods.
- It changes half of a small list, so it waits for approval.

`ga-warm-contacts` reaches 29 people against a floor of 100. The plan says so, instead of leaving you to wonder why it has no impressions.

**A limit to know about:** the sample tracks membership by account. In production, log it by contact too, or a new contact at an account already on the list won't be added.

## Common mistakes

- **Uploading a new list each time.** You lose the audience's history and make the platform rebuild it.
- **Leaving audience expansion on.** The platform quietly spends your ABM budget outside the account list.
- **Forgetting suppression on new campaigns.** `launch-qa` treats a missing exclusion as a blocker.
