#!/usr/bin/env bash
# Create the scheduled jobs, all paused. Review them with `hermes cron list`, then `hermes cron resume <job_id>`.
# Usage: DELIVER=telegram bash hermes/schedule.sh
# Times follow the "timezone" setting in ~/.hermes/config.yaml.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
deliver="${DELIVER:-local}"

job() {  # name, schedule, prompt, skills...
  local name="$1" schedule="$2" prompt="$3"
  shift 3
  local skills=()
  for s in "$@"; do skills+=(--skill "$s"); done
  hermes cron create "$schedule" "$prompt" "${skills[@]}" \
    --name "$name" --workdir "$repo" --deliver "$deliver"
  hermes cron pause "$name"
}

job gtm-daily "0 7 * * 1-5" \
  "Do the daily GTM run. Queue proposals, approve nothing, and send me the brief." \
  daily-gtm-run

job gtm-tracking-check "0 13 * * 1-5" \
  "Check for anomalies only. If there are none, reply 'Nothing unusual'. If you can't read the data, say so." \
  anomaly-triage

job gtm-search-terms "0 8 * * 1" \
  "Triage search terms and queue proposals. List the ones I need to decide." \
  search-term-triage

job gtm-weekly-report "0 14 * * 5" \
  "Write the weekly pipeline report. Put any tracking or coverage problem above the numbers." \
  pipeline-reporting anomaly-triage
