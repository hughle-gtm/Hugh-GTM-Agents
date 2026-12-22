# Hugh GTM Agents

**AI helpers for marketing teams that sell to businesses. Learn how they work, then build your own. You don't need to code.**

An "agent" here is an AI with a job description. This repo holds eight of them. Together they find out which companies visit your site, decide which ones matter, build ad audiences, spot tired ads, check campaigns before launch, watch budgets, and report what ads brought in.

**Created by [Hugh Le](https://www.linkedin.com/in/duaonthemic/)**, a demand gen marketer who builds AI agents. This is a personal, independent project, not affiliated with any employer. See the [authorship and IP notice](NOTICE.md).

> **It's safe to try.** Everything runs on a made-up company called Lanternbase. Nothing here can spend money, touch an ad account or send an email.

## Pick your path

| I want to... | Use | Time |
|---|---|---|
| **Learn** what marketing agents can do | [Path 1](#path-1-learn-with-any-ai-chat): any AI chat, nothing to install | 5 minutes |
| **See them work** and set them up for my company | [Path 2](#path-2-let-an-ai-app-run-it-for-you): an AI app that can open folders | 20 minutes |
| **Run the code myself** | [Path 3](#path-3-run-it-yourself): a terminal | 2 minutes |

New to this? Start with Path 1.

## Path 1: Learn with any AI chat

Works with Claude, ChatGPT, Gemini or any chat that accepts files.

1. Open **[llms-full.txt](llms-full.txt)**. It holds the guides, instructions and settings in one file.
2. Above the text, on the right, click the **down-arrow button** (it says "Download raw file" when you point at it). The file goes to your Downloads folder.
3. Start a new chat in your AI and **attach the file**, the way you'd attach a PDF.
4. **Copy this, paste it and send:**

```text
You are my marketing AI coach. Use only the attached file as your source.

First, explain in plain words what these agents do. Follow one example
company from its first website visit to a sales alert.

Then ask me about my company, one question at a time. After five or six
questions, tell me which agent I should build first, why, and exactly
what data I need to export to start.

I'm not technical, so explain any term the first time you use it. If the
file doesn't cover something, say so instead of guessing.
```

**You should see** a plain-English tour, then the first question about your company.

More prompts to copy: [write my account scoring, check my ads, review my search terms, find out why conversions dropped](prompts/README.md).

## Path 2: Let an AI app run it for you

You need an AI app that can work with a folder on your computer. These steps use the Claude desktop app ([download for Mac or Windows](https://code.claude.com/docs/en/desktop)). Codex and similar apps work too, with slightly different buttons. Some apps need a paid plan.

1. At the top of this page, click the green **Code** button, then **Download ZIP**.
2. Find the ZIP in your Downloads and unzip it (double-click on a Mac; right-click, then **Extract All** on Windows). You get a folder called `Hugh-GTM-Agents-main`.
3. Open the Claude app, sign in and click the **Code** tab. Choose to work on your own computer (**Local**), then open the folder menu by the message box and pick `Hugh-GTM-Agents-main`.
4. **Copy this, paste it and send:**

```text
Read AGENTS.md. Then run the demo and walk me through the daily brief it
creates, in plain words. If something needs installing, tell me what it is
and ask me first.
```

5. When you're ready to use your own company, send this:

```text
Use the adapt-to-my-company skill to set this up for my company. Interview
me one question at a time. I'm not technical.
```

**You should see** a one-page brief like [this example](examples/daily_brief.md): what's broken, what needs your decision, and which accounts Sales should call.

You don't need to type any commands. If the app asks to run `python3 -m gtm_agents demo`, that's the demo, and it's safe to allow.

## Path 3: Run it yourself

You need [Python](https://www.python.org/downloads/) 3.11 or newer. Nothing else.

1. Download and unzip the project (Path 2, steps 1 and 2).
2. Open **Terminal** on a Mac, or **PowerShell** on Windows. It's a window where you type commands.
3. Type `cd` and a space, drag the unzipped folder into the window, and press Enter.
4. Paste this and press Enter (on Windows, type `python` instead of `python3`):

```bash
python3 -m gtm_agents demo
```

5. In the project folder, open the new `out` folder, then open `daily_brief.md` in any text editor.

## Meet the agents

| Agent | The question it answers | Read its job description |
|---|---|---|
| **Account intelligence** | Which companies are on our site, and who should Sales call? | [open](agents/account-intelligence.md) |
| **Audience builder** | Who should see our ads today, and who should stop seeing them? | [open](agents/audience-builder.md) |
| **Creative producer** | Which ads are worn out, and what should replace them? | [open](agents/creative-producer.md) |
| **Launch QA** | Is this campaign safe to switch on? | [open](agents/launch-qa.md) |
| **Budget pacer** | Will we land the month on budget? | [open](agents/budget-pacer.md) |
| **Performance watchdog** | What broke yesterday? | [open](agents/performance-watchdog.md) |
| **Search term miner** | Which Google searches waste money, and which should we chase? | [open](agents/search-term-miner.md) |
| **Pipeline analyst** | What did our ad spend bring in? | [open](agents/pipeline-analyst.md) |

Each agent follows one or more **skills**: step-by-step instructions with examples and common mistakes. They're plain text, and worth reading even if you never run anything. Good ones to start with: [scoring accounts](skills/abm-scoring/SKILL.md), [spotting tired ads](skills/creative-refresh/SKILL.md) and [pacing budgets](skills/budget-pacing/SKILL.md).

## Who's in charge?

You are. The agents work alone on low-risk jobs, such as keeping an ad audience up to date. Budget changes, launches, pausing and new keywords wait until a named person says yes. The rules are in [one short file](config/policy.toml), and [this page](docs/guardrails.md) explains them.

## Words you'll see

| Word | Meaning |
|---|---|
| **ABM** (account-based marketing) | Advertising to a chosen list of companies instead of everyone |
| **De-anonymize** | Work out which *company* a visitor is from. Never which person |
| **Tag** | A label on a company, such as `tier:1` (top priority) or `stage:engaged` (warming up) |
| **MQA** (marketing-qualified account) | A company active enough for Sales to call |
| **Pacing** | Whether you'll spend your budget by month end: not too fast, not too slow |
| **Creative** | The ad itself: words and image |
| **Pipeline** | The value of qualified sales deals |
| **Skill** | Written instructions an AI follows for one job |
| **Repo** | A project folder on GitHub, like this one |

## Questions

**Do I need to pay for anything?** This project is free. Your AI chat or app may charge.

**Can I use my own company's data?** Yes, with Path 2. Your AI will tell you which exports it needs. Keep real data in the folder `data/private`, which is set up never to be uploaded to GitHub. Check your company's rules before you give customer data to any AI tool.

**Will it change my ads?** No. It stops at writing down the change it would make. Connecting it to real ad accounts is a job for a developer; [platform notes](docs/platform-notes.md) is where they should start.

**Something didn't work.** Copy the error message, paste it into your AI and ask "What does this mean, and how do I fix it?" If the command isn't found, Python probably isn't installed.

**Are the numbers benchmarks?** No. The results are made up, and limits such as "20% at a time" are sensible starting points to adjust.

---

## For technical readers

```mermaid
flowchart LR
  A[Web and product events<br/>PostHog] --> W[(ClickHouse)]
  B[IP-to-company providers] --> W
  C[Intent data and CRM] --> W
  W --> I[De-anonymize] --> S[Score] --> T[Tag]
  T --> AU[Audiences]
  T --> SA[Sales alerts]
  P[Ad platform results] --> AN[Anomalies] --> PA[Pacing]
  P --> CR[Creative] & ST[Search terms]
  AU & CR & PA & ST --> Q{Policy}
  Q -->|low risk| R[API requests, not sent]
  Q -->|money| H[Person approves] --> R
```

- **Code does the maths, the model does the judgment.** Scores, pacing and statistics are tested Python with no dependencies. The scoring also exists as ClickHouse SQL, and a test checks that the two agree.
- **API requests** for Google, LinkedIn, Meta and Reddit are written to a file, never sent. They haven't been run against live accounts.

| Path | What's there |
|---|---|
| [`agents/`](agents), [`skills/`](skills) | Agent roles, and skills in the open [Agent Skills](https://agentskills.io) format |
| [`gtm_agents/`](gtm_agents), [`tests/`](tests) | The Python and its tests |
| [`config/`](config) | Weights, tag rules, audiences, thresholds, policy |
| [`warehouse/`](warehouse) | ClickHouse schema, identity and scoring SQL |
| [`docs/`](docs) | [Architecture](docs/architecture.md), [guardrails](docs/guardrails.md), [build order](docs/build-order.md), [platform notes](docs/platform-notes.md), [scheduling with Hermes](docs/run-on-hermes.md) |

## Credit and license

© 2026 Hugh Le. Free to use and adapt under the [MIT License](LICENSE), as long as you keep the copyright notice. Independent personal project, not affiliated with or endorsed by any employer or by the companies named here. Full details: [NOTICE.md](NOTICE.md).
