"""Build llms-full.txt: the repo's knowledge in one file, for people who paste into a chat AI."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = [
    "README.md", "NOTICE.md", "AGENTS.md", "docs/architecture.md", "docs/guardrails.md", "docs/build-order.md",
    "skills/daily-gtm-run/SKILL.md", "skills/adapt-to-my-company/SKILL.md", "skills/account-deanonymization/SKILL.md",
    "skills/abm-scoring/SKILL.md", "skills/abm-tagging/SKILL.md", "skills/dynamic-audiences/SKILL.md",
    "skills/creative-refresh/SKILL.md", "skills/creative-production/SKILL.md", "skills/launch-qa/SKILL.md",
    "skills/budget-pacing/SKILL.md", "skills/anomaly-triage/SKILL.md", "skills/search-term-triage/SKILL.md",
    "skills/pipeline-reporting/SKILL.md", "agents/*.md", "config/*.toml", "warehouse/*.sql",
    "docs/platform-notes.md", "docs/run-on-hermes.md", "examples/daily_brief.md", "prompts/README.md",
]


def build() -> str:
    out = ["Hugh GTM Agents: the whole repo's knowledge in one file.\n"
           "Example AI agents for B2B demand generation. The company, accounts and numbers are made up.\n"
           "Copyright (c) 2026 Hugh Le. MIT License: keep this notice in copies. Independent personal project; see NOTICE.md.\n"
           "Source: https://github.com/hughle-gtm/Hugh-GTM-Agents\n"]
    for pattern in PARTS:
        files = sorted(ROOT.glob(pattern))
        if not files:
            sys.exit(f"Nothing matches {pattern}")
        for path in files:
            out.append(f'\n<file path="{path.relative_to(ROOT).as_posix()}">\n{path.read_text(encoding="utf-8").strip()}\n</file>\n')
    return "".join(out)


if __name__ == "__main__":
    (ROOT / "llms-full.txt").write_text(build(), encoding="utf-8")
    print(f"llms-full.txt: {len(build()):,} characters")
