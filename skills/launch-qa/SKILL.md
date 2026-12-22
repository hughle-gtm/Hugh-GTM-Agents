---
name: launch-qa
description: Check a campaign before launch - naming, UTMs, URLs, exclusions, conversion goal, geography, budget ceiling, paused status, ABM settings and programmatic frequency caps - and return ready, review or blocked. Use before any campaign goes live on Google, LinkedIn, StackAdapt, Meta or Reddit.
license: MIT
metadata:
  author: Hugh Le
---
# Campaign launch QA

**Goal:** catch the mistakes that cost real money or lose attribution before the campaign spends a dollar.

Run `python3 -m gtm_agents qa drafts.json` (it exits 1 if anything is blocked). Rules: `config/launch_qa.toml`. Code: `gtm_agents/launch_qa.py`.

## What it checks

| Check | Severity | What goes wrong without it |
|---|---|---|
| Name has all 7 parts, each an allowed word, and a month that isn't past | Blocker | Can't report by tier, segment or stage |
| All four UTMs match platform, campaign and ad | Blocker | Spend with no pipeline attached to it |
| HTTPS, on your own domain | Blocker | Broken or disapproved ads |
| Customers, competitors, employees excluded | Blocker | You pay to advertise to customers |
| Conversion goal is a real one, not a page view | Blocker | Bidding optimizes toward nothing |
| Locations set | Blocker | The campaign serves worldwide |
| Budget in range | Blocker | One extra zero |
| Created paused | Blocker | It's live before anyone looked |
| Audience expansion off (ABM) | Blocker | Budget leaks outside the account list |
| Frequency cap (programmatic) | Blocker | The same person sees it 60 times |
| Reach over the minimum (ABM) | Warning | It never serves |
| Partner network off (ABM) | Warning | Cheap clicks on poor placements |
| Site list (programmatic) | Warning | Made-for-advertising sites |
| Three or more ads | Warning | Nothing to learn from |

## Steps

1. Write the draft as JSON in the shape of `data/sample/launch_drafts.json`. StackAdapt drafts also need `"frequency_cap"` (for example `"3 per day"`) and `"site_list"`. Check the ad copy separately with `lint`.
2. Run the check. The campaign's owner fixes every blocker, then you check again.
3. For each warning, fix it or get a person to say in writing that it's intended.
4. Do the checks code can't:
   - Open each landing page on a phone. Does the headline keep the promise the ad made?
   - Submit the form with a test email. Did it reach the CRM with its UTMs?
   - Did the conversion fire in the platform's own diagnostics?
5. Hand over: name, status, issues fixed, warnings accepted and by whom. **A person switches it on.**
6. Look again 24 hours after launch: spending, approved, converting, right placements.

## Worked example (sample data)

- `abm_li_t1_fintech_engaged_roi-guide_202701` is **ready**.
- `ABM StackAdapt Fintech Jan` is **blocked**. It has no usable name, one ad points to another domain over http, it's $900 a day with no conversion goal and no frequency cap, and it's already set to active.
- The healthcare opportunity campaign needs **review**: reach of 140 may not serve. For an open-deal audience that may be fine, but a person should say so.
