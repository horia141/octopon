#!/usr/bin/env bash

#MISE description="Open the web UI of an instance that runs in the browser"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"

set -euo pipefail

source tasks/run/_common.sh

instance="$(instance_name "${usage_instance:-}")"
file="$RUN_ROOT/$instance/webui.url"

if ! is_running "$instance" || [[ ! -f "$file" ]]; then
  log error "Instance $instance is not up. Start it first: mise run run:srv --instance $instance"
  exit 1
fi

# Linux has the first, and macOS the second.
for opener in xdg-open open; do
  if command -v "$opener" >/dev/null; then exec "$opener" "$(cat "$file")"; fi
done
log error "There is nothing to open a browser with. The web UI is at $(cat "$file")"
exit 1
