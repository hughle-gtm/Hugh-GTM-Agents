# Ad platform notes

Checked December 2026. Ad APIs change monthly, so follow the link before you build. Nothing in this repo has been run against a live ad account.

## What each platform needs

| Platform | API | Audience key | Notes |
|---|---|---|---|
| Google Ads | REST/gRPC, [v26](https://developers.google.com/google-ads/api/docs/sunset-dates) | Hashed email | Customer Match goes through the [Data Manager API](https://developers.google.com/data-manager/api/devguides/audiences/send-audience-members) for anyone new since April 2026 ([announcement](https://developers.google.com/ads/blog/posts/2026/03/changes-to-customer-match-support-in)) |
| LinkedIn | REST with a monthly version header, [202611](https://learn.microsoft.com/en-gb/linkedin/marketing/integrations/recent-changes) | Company or hashed email | The Audiences program needs approval (`rw_dmp_segments`). Apply early |
| Meta | Graph API, v25 or later | Hashed email | Up to [10,000 people per request](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/custom-audiences) |
| Reddit | [Ads API v3](https://ads-api.reddit.com/docs/) | Hashed email | 2,500 people per request |
| StackAdapt | GraphQL, plus a [TypeScript SDK](https://www.npmjs.com/package/@stackadapt/pa-typescript-sdk) with a sandbox | Company domain | Ask your account team for a token |

## Things that catch people out

- **Google developer tokens** were sunset in September 2026. [Access now follows your Google Cloud project](https://developers.google.com/ads/blog/posts/2026/09/new-onboarding-experience-for-google-ads-api). Older tutorials are wrong about setup.
- **Google offline conversions** also moved to the Data Manager API for developers who weren't already using the old upload ([deprecations](https://developers.google.com/google-ads/api/docs/deprecations)).
- **LinkedIn company lists**: LinkedIn suggests at least 1,000 companies per list, and processing can take up to 48 hours ([docs](https://learn.microsoft.com/en-us/linkedin/marketing/matched-audiences/create-and-manage-list-uploads)). Under 300 matched members, the audience won't serve.
- **LinkedIn accounts hold 1,000 audience segments at most** (since August 2026). Update segments; don't make a new one each week.
- **Budget units differ.** Google: micros. Meta: cents. LinkedIn: a decimal string.
- **Google can spend 2x the daily budget in a day** and caps the month at 30.4x ([help](https://support.google.com/google-ads/answer/10486637)).

## How far each request template was checked

| Template in `adapters.py` | Status |
|---|---|
| Meta audience add and remove | Matched to the docs |
| Google audience sync (Data Manager) | Address and top-level fields matched to the docs. Confirm the nested fields |
| Google budgets and keywords | Standard mutate shape. Confirm against the v26 reference. Sent with `validateOnly: true` |
| LinkedIn company sync | Address pattern and actions follow the docs. The docs example uses `companyName`; confirm the domain field and batch size |
| LinkedIn and Meta budgets | Common pattern. Confirm against the current reference |
| Reddit audience sync | Batch size confirmed. Confirm the field names |
| Reddit budgets, all StackAdapt | No template on purpose. Build these from the current reference or schema |

## MCP servers

MCP (Model Context Protocol) lets an AI tool use a service directly, without custom code. Good for questions; use the API for scheduled jobs.

| Platform | Official server? | Can it make changes? |
|---|---|---|
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server) | No, read-only |
| Meta | Yes, in open beta | Yes, so limit which tools the agent gets |
| StackAdapt | Yes, `https://mcp.stackadapt.com` ([third-party review](https://www.get-ryze.ai/best-mcp-for-stackadapt)) | Reported as read-only |
| LinkedIn, Reddit | None found as of [July 2026](https://www.markifact.com/blog/state-of-advertising-mcps) | Use the API |

Third-party servers exist for all of these. Before you use one, find out who runs it: it holds the keys to your ad accounts.
