#!/usr/bin/env bash

#MISE description="List the instances, and where those that run are"

set -euo pipefail

source tasks/run/_common.sh

for folder in "$RUN_ROOT"/*/; do
  if [[ ! -d "$folder" ]]; then
    echo "No instances yet."
    exit
  fi
  instance="$(basename "$folder")"
  if is_running "$instance"; then
    echo "$instance (running)"
    for file in "$folder"*.url; do
      if [[ -f "$file" ]]; then echo "  $(basename "$file" .url): $(cat "$file")"; fi
    done
  else
    echo "$instance"
  fi
done
