# Run it on a schedule with Hermes

[Hermes Agent](https://hermesagent.com/docs/) is an open-source agent that runs on your own machine, with skills, scheduled jobs and any model. A Mac Mini on a desk or a small cloud server is enough. The skills and schedule were tested with Hermes 0.19.0.

## 1. Point Hermes at these skills

```bash
git clone https://github.com/hughle-gtm/Hugh-GTM-Agents.git ~/Hugh-GTM-Agents
```

Add the settings you need from [`hermes/config.example.yaml`](../hermes/config.example.yaml) to `~/.hermes/config.yaml`. The main one:

```yaml
skills:
  external_dirs:
    - ~/Hugh-GTM-Agents/skills
```

Each skill is now a slash command, such as `/daily-gtm-run`. When a job runs with the repo as its working directory, Hermes also reads `AGENTS.md`.

## 2. Choose models by job

Any endpoint that speaks the OpenAI format works, so you can route open models such as GLM or Kimi through one provider.

| Job | Model |
|---|---|
| Scores, pacing, checks | None. It's Python |
| Sorting search terms, tidying industries | Small open model |
| Diagnosis, copy, reports | Your strongest model |

## 3. Schedule the jobs

```bash
bash hermes/schedule.sh
```

It creates four jobs, all **paused**:

| Job | When | Does |
|---|---|---|
| gtm-daily | Weekdays 7:00 | Full run and brief |
| gtm-tracking-check | Weekdays 13:00 | Alerts only |
| gtm-search-terms | Mondays 8:00 | Search terms |
| gtm-weekly-report | Fridays 14:00 | Pipeline report |

Check them with `hermes cron list --all`, then turn one on with `hermes cron resume gtm-daily`. Jobs only fire while the Hermes gateway is running (`hermes gateway install`).

## 4. Laptop, Mac Mini or cloud server?

| | Mac Mini | Cloud server |
|---|---|---|
| Good for | Files on your machine, a logged-in browser | Always on, webhooks |
| Watch out for | Sleep mode, home internet | Locking it down, patching |

Run each job in **one** place. Two copies of the same job means two sets of proposals.

## 5. Keep it safe

- Keep `approvals.cron_mode: deny`, so a scheduled run can't wave through a risky command.
- Keys go in `~/.hermes/.env`, never in the config file or this repo.
- Give Hermes read-only ad platform keys. See [guardrails](guardrails.md).

## Claude Code instead

Clone the repo and run `claude` inside it. `.claude/agents` and `.claude/skills` point at the folders here, so the agents and skills load by themselves. On Windows, if those links don't work, copy `agents/` and `skills/` into `.claude/`.
