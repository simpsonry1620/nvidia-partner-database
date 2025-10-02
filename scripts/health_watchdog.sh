#!/usr/bin/env bash
set -euo pipefail

# Configuration
CONTAINERS=("nvidia-partner-postgres" "nvidia-partner-app")
SLACK_WEBHOOK_URL="${SLACK_WEBHOOK_URL:-}"
HOSTNAME_LABEL=$(hostname)

notify_slack() {
  local message="$1"
  if [[ -n "$SLACK_WEBHOOK_URL" ]]; then
    curl -fsS --max-time 5 -H 'Content-type: application/json' \
      --data "{\"text\": \"${message//\"/\\\"}\"}" "$SLACK_WEBHOOK_URL" || true
  fi
}

any_unhealthy=false
for name in "${CONTAINERS[@]}"; do
  if ! docker inspect "$name" >/dev/null 2>&1; then
    echo "$name: not found"
    notify_slack ":warning: [$HOSTNAME_LABEL] $name not found"
    any_unhealthy=true
    continue
  fi
  status=$(docker inspect --format '{{.State.Status}}' "$name" || echo unknown)
  health=$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}' "$name" || echo none)
  echo "$name => status=$status health=$health"
  if [[ "$status" != "running" || "$health" == "unhealthy" ]]; then
    notify_slack ":warning: [$HOSTNAME_LABEL] $name status=$status health=$health"
    any_unhealthy=true
  fi
done

if [[ "$any_unhealthy" == true ]]; then
  exit 1
fi
echo "All containers healthy."

