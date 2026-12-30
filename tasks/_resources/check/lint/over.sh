#!/usr/bin/env bash

# Run a command over files of the repository: over.sh <pathspec>... -- <command>...
# It does not run if there are none, as many tools take that for "everything" or for stdin.

set -euo pipefail

source tasks/_common.sh

specs=()
while [[ "$1" != "--" ]]; do
  specs+=("$1")
  shift
done
shift

files=()
while IFS= read -r file; do files+=("$file"); done < <(repo_files "${specs[@]}")
if [[ ${#files[@]} -eq 0 ]]; then
  echo "Nothing to check yet."
  exit 0
fi
"$@" "${files[@]}"
