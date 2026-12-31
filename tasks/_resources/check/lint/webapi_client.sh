#!/usr/bin/env bash

# Check that the client in git is what the server gives now.

set -euo pipefail

mkdir -p .build-cache/apigen
expected="$(mktemp -d .build-cache/apigen/XXXXXX)"
trap 'rm -rf "$expected"' EXIT

bash tasks/_resources/apigen/webapi_client.sh "$expected"
if ! diff --recursive --brief gen/ts/webapi-client/gen "$expected"; then
  echo "The client is not what the server gives: mise run generate-client-code" >&2
  exit 1
fi
