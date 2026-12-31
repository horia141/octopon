#!/usr/bin/env bash

# Generate the TypeScript client of the web API into a folder: webapi_client.sh <folder>
# The server only describes itself, and does not run. So this needs neither Docker nor a database.

set -euo pipefail

output="$1"
mkdir -p .build-cache/apigen
work="$(mktemp -d .build-cache/apigen/XXXXXX)"
trap 'rm -rf "$work"' EXIT

# These win over the config, so that everybody gets the same client.
UNIVERSE=dev ENV=local INSTANCE=apigen \
  python -m octopon.webapi.main --only-describe "$work/openapi.json"

pnpm exec openapi \
  --input "$work/openapi.json" \
  --output "$output" \
  --client fetch \
  --name ApiClient
