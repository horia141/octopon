#!/usr/bin/env bash

#MISE description="Make an app from each template, and run what it has: its install, check, test and builds"
#USAGE arg "[template]" help="Only this one"
#USAGE complete "template" run="ls -d templates/*/ | xargs -n1 basename"

set -euo pipefail

folder="$(mktemp -d)"
trap 'rm -rf "$folder"' EXIT

# A long name with everything that could mean something else in a file.
python tasks/_resources/test/make_apps.py "$folder" "${usage_template:-}" \
  --name "Ada's \"Big\" App 🚀 {{slug}} \\ <b>*for* [everybody]</b> who has a rather long name"

# An app has only its own tools and settings, and none of ours. CI has ours on the path of everything.
path="$(tr ':' '\n' <<<"$PATH" | grep -v "^$PWD/" | paste -sd: -)"
in_app() {
  (
    cd "$app"
    # What mise notes down for itself also leads back to ours.
    unset "${!__MISE_@}" UV_LOCKED UV_PROJECT_ENVIRONMENT UV_PYTHON_PREFERENCE VIRTUAL_ENV
    PATH="$path" MISE_TRUSTED_CONFIG_PATHS="$folder" mise run "$@"
  )
}

for app in "$folder"/*; do
  echo "== $(basename "$app")"
  for task in install check test lint:fix; do in_app "$task"; done
  for build in "$app"/tasks/build/*.sh; do
    if [[ -f "$build" ]]; then in_app "build:$(basename "$build" .sh)"; fi
  done
  # What was made is ignored, and nothing had to be fixed or locked again.
  changed="$(git -C "$app" status --porcelain)"
  if [[ -n "$changed" ]]; then
    echo "These should not have changed in $(basename "$app"):" >&2
    git -C "$app" --no-pager diff >&2
    echo "$changed" >&2
    exit 1
  fi
done
