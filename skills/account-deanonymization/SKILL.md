---
name: account-deanonymization
description: Resolve anonymous website visits to companies using first-party identity and IP-to-company providers, with a confidence waterfall. Use for website visitor identification, reverse IP, "which companies are on our site", matching PostHog events to accounts, or debugging a low match rate.
license: MIT
metadata:
  author: Hugh Le
---
# De-anonymize web visits to accounts

**Goal:** every web event ends up with a company and a method, or an honest `unresolved`. A wrong company is worse than no company, because Sales will call it.

Run `python3 -m gtm_agents resolve`. Code: `gtm_agents/identity.py`. SQL: `warehouse/02_identity.sql`.

## The waterfall

| Order | Method | Rule | Trust |
|---|---|---|---|
| 1 | `known_person` | The visitor gave a work email at any time | Highest. Also applies to their earlier anonymous visits |
| 2 | `provider_agree` | Two providers name the same company | High, even if one is unsure |
| 3 | `single_provider` | Only one provider answers, at 0.80 or above | Fine for ads. Check before outreach |
| - | `unresolved` | Conflict, low confidence, ISP, hosting or VPN traffic | Don't guess |

Two providers naming **different** companies means `unresolved`, even if one says 0.95.

## Steps

1. **Capture identity.** Call your analytics tool's identify method when someone submits a form, signs up, or clicks through from a marketing email. In PostHog, also set the company with group analytics, so events carry `$groups: {"company": "<domain>"}`.
2. **Clean the inputs.** Drop free email domains and your own domain. Drop IPs marked `isp` or `hosting`: they tell you the broadband company, not the employer.
3. **Map aliases.** Subsidiaries and regional domains go in `accounts.alias_domains`, so `acme.co.uk` and `acme.com` add up to one account.
4. **Run the waterfall** and store the method and confidence with every event. You will need them when Sales asks "how do you know?"
5. **Watch coverage weekly.** Print the share by method. A sudden fall means a broken identify call or an expired provider key, and every score built on it is now wrong.

## Worked example (sample data)

`python3 -m gtm_agents resolve` ties 80% of 790 events to a company: 349 by known person, 206 by two providers agreeing, 75 by one provider. The other 160 stay unresolved on purpose. They include an IP where provider A says Quillbank (0.91) and provider B says Harborpay (0.88), and one that belongs to an internet provider, at 0.99.

The sample is tidier than real life. Remote work means many real visits come from home broadband, so expect a much lower rate.

## Privacy rules

- Resolve to a **company**, never to a named person. Someone's name only comes from what they typed in themselves.
- Load tracking only after consent where the law requires it (EU, UK and several US states). Ask counsel; this isn't legal advice.
- Say so in your privacy policy, and keep raw IPs for as short a time as you can.
- Outreach should never reveal the tracking. "I saw you on our pricing page" costs you the deal.

## Common mistakes

- **Trusting one vendor's match rate.** Test it: run the provider on visitors whose employer you already know and measure how often it's right.
- **Averaging confidences.** Agreement is evidence; an average hides a conflict.
- **Resolving on read, without storing the method.** You can't debug a score you can't trace.
