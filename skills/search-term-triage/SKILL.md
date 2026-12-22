---
name: search-term-triage
description: Review Google Ads search terms to add negatives, promote converting terms to exact keywords, and protect brand and category terms from being blocked. Use for search query mining, wasted spend, negative keyword lists, or tightening B2B search campaigns.
license: MIT
metadata:
  author: Hugh Le
---
# Search term triage

**Goal:** cut wasted search spend every week without ever blocking your own demand.

Run `python3 -m gtm_agents search-terms`, then `propose`. Settings: `config/search_terms.toml`. Code: `gtm_agents/search_terms.py`.

## The decision, in order

| # | If the term... | Then |
|---|---|---|
| 1 | has 2+ conversions and isn't a keyword | Propose it as an **exact** keyword |
| 2 | has converted at all | Keep |
| 3 | contains a protected phrase (brand, product, category) | A person reviews it once it costs as much as one conversion |
| 4 | contains a wrong-intent phrase (jobs, salary, free, course) | **Phrase** negative on that word |
| 5 | cost 1.5x your target with no conversions | **Exact** negative |
| 6 | anything else | Keep, not enough evidence |

One more guard runs last: if a phrase negative would also block a term that **has converted**, it isn't proposed. A person decides.

## Where the model helps

Rules catch the obvious. After they run, read the remaining terms and ask: *what was this person trying to do?*

- Different meaning, same words: "fire department incident command" isn't software.
- A service, not a product: "security incident response retainer" wants a consultant.
- A segment you didn't plan for: "on call software for hospitals" isn't waste. It may need its own ad group and page.

Return your reading as suggestions with a reason. Don't add them as negatives yourself.

## Steps

1. Pull 30 to 90 days of search terms with cost, clicks and conversions. If your sales cycle is long, bring in qualified leads too.
2. Run the triage. Read `review` first.
3. Look for themes in the negatives. Ten "jobs" terms are one phrase negative, not ten exact ones.
4. New exact keywords start paused, with an ad that says what the searcher typed.
5. Next week, check that conversions held after the negatives went in. If they fell, look there first.

## Worked example (sample data)

- **Add keyword:** "incident management tool for sre", 4 conversions from $430.
- **Phrase negatives:** "jobs", "free", "definition". Matching is by whole word, so "free" doesn't catch "freelance incident consultant".
- **Review:** "incident management course". Blocking "course" would also block "incident command course for sre teams", which converted.
- **Review:** "on call software for hospitals", $260 and no conversions. It holds a protected phrase, so a person decides.
