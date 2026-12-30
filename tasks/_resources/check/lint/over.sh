#!/usr/bin/env bash

# Run a command over files of the repository: over.sh <pathspec>... -- <command>...
# It fails if there are none, as a pattern that finds nothing would otherwise pass for good. One that
# leaves something out has to start with the same folder, or git may leave out everything.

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
  echo "There is nothing like ${specs[*]}" >&2
  exit 1
fi
"$@" "${files[@]}"
