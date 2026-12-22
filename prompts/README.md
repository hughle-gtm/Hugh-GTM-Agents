# Prompts to paste

Attach [`llms-full.txt`](../llms-full.txt) to a chat AI, or open this repo in a coding agent. Then paste any of these.

## Learn

**The tour**
> Using this repo as your source, explain how these demand gen agents work together. Use one account, Harborpay, and follow it from an anonymous visit to a sales alert and an ad audience. Keep it to one page, no jargon.

**Teach me one skill**
> Teach me the ABM scoring skill. Explain the formula with a small example I can do by hand, then quiz me with three questions, one at a time.

**Challenge it**
> Act as a skeptical VP of Marketing. What are the five weakest assumptions in this system, what could go wrong with each, and how would I test it?

## Build

**Pick my first agent**
> Ask me up to six questions about my company, one at a time: team size, ad platforms, spend, CRM, analytics, biggest pain. Then recommend which agent to build first, using docs/build-order.md, and list exactly what data I need to export.

**Write my scoring model**
> Interview me about our best customers. Then write my own config/scoring.toml with a comment on each weight saying why. Mark every value I didn't confirm as "default".

**Write my tags and audiences**
> Based on my scoring config, propose tag rules and audiences in the format of config/tags.toml and config/audiences.toml. For each audience, say which campaign it feeds and what would make it too small to serve.

**Write a new skill**
> I want a new skill for [webinar follow-up]. Follow the structure of the skills in this repo: goal, decision table in order, steps, worked example, common mistakes. Ask me what a good outcome looks like before you write.

## Use

**Check my ads**
> Here are 5 ads and the proof I have for each claim. Check them against the creative-production rules. List what fails and why, then rewrite only the failing ones.

**Review my search terms**
> Here is a search terms export. Apply the search-term-triage decision table in order. Show me what you'd block, what you'd promote, and what you want me to decide.

**Diagnose a drop**
> Conversions fell this week. Take me through the anomaly-triage diagnosis order one question at a time. Don't suggest a cause until we've ruled out tracking.

When you use a chat AI without running the code, ask it to show its arithmetic, and check it. The repo's own rule is that code does the maths.
