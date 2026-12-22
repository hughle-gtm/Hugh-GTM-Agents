# Build your own: what to do first

Most teams start with the exciting part, AI that changes budgets. Start with what makes the rest trustworthy.

| Step | Build | You're done when |
|---|---|---|
| 1 | **Naming and UTMs.** Agree on the taxonomy and run `launch-qa` on every new campaign | A new campaign can't launch with a bad name |
| 2 | **Watchdog.** Daily anomaly check, read-only | It caught a real problem before a person did |
| 3 | **Identity.** Match visits to companies and store the method | You know your match rate, and tested it on known visitors |
| 4 | **Score and tags** | Reps agree with most of the top 20 |
| 5 | **One dynamic audience**, on one platform, with suppression | It updated itself for two weeks and customers stayed out |
| 6 | **Pacing proposals**, approved by a person | You approve most of them without changes |
| 7 | **Creative** briefs, drafts and lint | Review takes minutes, and nothing false gets through |
| 8 | **More autonomy**, one action type at a time | The [checklist](guardrails.md#before-you-turn-on-auto-for-anything) is ticked |

## If you only have a day

Do step 2. Export 45 days of performance to `daily_performance.csv`, list your campaigns in `campaigns.csv`, and run `anomalies` and `pacing`. No warehouse, no API keys, no risk.

## How to tell if it's working

Track these, not "number of agents":

- **Proposals accepted without changes.** Low means the thresholds are wrong.
- **Time from problem to alert**, especially for broken tracking.
- **Share of target accounts reached**, and how many moved up a stage.
- **Hours the team stopped spending** on exports, list uploads and checks.
- **Qualified pipeline**, with a holdout group so you know the ads caused it.
